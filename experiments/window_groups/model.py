"""GPU side of the window-group pilot: model, example tensors, decoder prefix, batched suffix.

Intervention (same as upstream `modeling_llama_self.py` and `measurement_validity/engine.py`):
before decoder layer `boundary` only the visual tokens of the kept windows survive;
all text tokens are kept and every token keeps its original RoPE position.

Teacher forcing: the input is prompt + all T reference tokens; the last T+1 logits
predict the T reference tokens and then EOS. Layers before the boundary see the
whole sequence and are computed once per example and boundary (`prefix`); only the
layers from the boundary on are run for each kept set, in batches of equal length.
"""
import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np

from protocol import EOS, NWIN, OFFSET, PATCHES, tokens_of, window_tokens

# PRUKEN_ROOT lets the frozen copy in artifacts/<run>/source find the repository.
ROOT = Path(os.environ.get('PRUKEN_ROOT', Path(__file__).resolve().parents[2]))
UPSTREAM_ENV = ['SAVE_NUM_LIST', 'PRUNED_LAYER_LIST', 'METHOD_PRE', 'PRUNE_STG', 'METHOD_LLM',
                'SIZE', 'X', 'Y', 'DATASET']


def setup_environment():
    """Must run before importing llava: the vendored attention reads these variables."""
    os.environ.setdefault('HF_HOME', str(ROOT/'artifacts/hf-cache'))
    for key in UPSTREAM_ENV:
        os.environ.pop(key, None)
    upstream = str(ROOT/'third_party/information-horizon')
    if upstream not in sys.path:
        sys.path.insert(0, upstream)


def load(backend='flash_attention_2'):
    setup_environment()
    import torch
    from llava.model.builder import load_pretrained_model
    from llava.model.language_model.llava_llama import LlavaConfig
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.benchmark = False
    assert torch.cuda.device_count() == 1, 'expected exactly one visible GPU'
    models = json.loads((ROOT/'artifacts/models.json').read_text())
    path = models['liuhaotian/llava-v1.5-7b']['path']
    config = LlavaConfig.from_pretrained(path)
    config.pruned_config = None
    config.mm_vision_tower = models['openai/clip-vit-large-patch14-336']['path']
    tokenizer, model, processor, _ = load_pretrained_model(path, None, 'llava-v1.5-7b', config=config,
        device_map='cuda:0', attn_implementation=backend)
    model.eval()
    assert model.config.image_aspect_ratio == 'pad'
    assert not getattr(model.config, 'mm_use_im_start_end', False)
    assert all(p.device.type == 'cuda' for p in model.parameters())
    return tokenizer, model, processor, models


@dataclass
class Example:
    question_id: int
    reference_ids: list
    ids: object          # (1, prompt tokens) with the image marker
    pixels: object
    size: tuple          # original (width, height)
    embeds: object       # (1, n, d) prompt with 576 visual rows at 35..610
    teacher: object      # (1, n+T, d) prompt + reference
    positions: object    # (1, n+T)
    targets: object      # (T+1,) reference + EOS
    n: int

    @property
    def width(self):
        return self.size[0]

    @property
    def height(self):
        return self.size[1]


def prepare_example(tokenizer, model, processor, example, images_dir):
    import torch
    from PIL import Image
    from llava.constants import IMAGE_TOKEN_INDEX
    from llava.conversation import conv_templates
    from llava.mm_utils import process_images, tokenizer_image_token
    conv = conv_templates['vicuna_v1'].copy()
    conv.append_message(conv.roles[0], '<image>\n'+example['prompt'])
    conv.append_message(conv.roles[1], None)
    prompt = conv.get_prompt()
    assert prompt == example['rendered_prompt'], example['question_id']
    ids = tokenizer_image_token(prompt, tokenizer, IMAGE_TOKEN_INDEX, return_tensors='pt').unsqueeze(0).cuda()
    assert (ids[0] == IMAGE_TOKEN_INDEX).nonzero().flatten().tolist() == [OFFSET]
    image = Path(images_dir)/(example['image_id']+'.jpg')
    assert hashlib.sha256(image.read_bytes()).hexdigest() == example['image_sha256'], image
    dtype = next(model.parameters()).dtype
    with Image.open(image) as im:
        size = im.size
        pixels = process_images([im.convert('RGB')], processor, model.config).to('cuda', dtype)
    with torch.inference_mode():
        embeds = model.prepare_inputs_labels_for_multimodal(ids, None, None, None, None, pixels,
                                                            image_sizes=[size])[4]
        n = embeds.shape[1]
        assert n == ids.shape[1]-1+PATCHES
        reference = torch.tensor(example['reference_ids'], device='cuda')
        teacher = torch.cat([embeds, model.model.embed_tokens(reference)[None]], dim=1)
    positions = torch.arange(teacher.shape[1], device='cuda')[None]
    targets = torch.cat([reference, torch.tensor([EOS], device='cuda')])
    return Example(example['question_id'], list(example['reference_ids']), ids, pixels, size,
                   embeds, teacher, positions, targets, n)


def synchronize():
    import torch
    torch.cuda.synchronize()


def _mask(layer, h):
    """None for FlashAttention (causal inside the kernel), additive causal mask otherwise."""
    import torch
    if 'FlashAttention' in type(layer.self_attn).__name__:
        return None
    q = h.shape[1]
    allowed = torch.ones(q, q, dtype=torch.bool, device=h.device).tril()
    return torch.zeros(q, q, device=h.device, dtype=h.dtype).masked_fill(~allowed, torch.finfo(h.dtype).min)[None, None].expand(h.shape[0], 1, q, q)


def _run_layers(layers, h, positions):
    for layer in layers:
        h = layer(h, attention_mask=_mask(layer, h), position_ids=positions, past_key_value=None,
                  output_attentions=False, use_cache=False)[0]
    return h


def prefix(model, ex, boundary):
    """Hidden state entering layer `boundary` for the full (unpruned) teacher sequence."""
    import torch
    with torch.inference_mode():
        return _run_layers(model.model.layers[:boundary], ex.teacher, ex.positions)


def keep_index(ex, windows):
    total = ex.teacher.shape[1]
    return (list(range(OFFSET)) + [OFFSET+t for t in tokens_of(windows)]
            + list(range(OFFSET+PATCHES, total)))


def evaluate(model, ex, h, boundary, window_sets, token_budget=65536):
    """Teacher-forced log-probs of reference+EOS for each kept window set.

    Returns, per set and in input order, {'logprobs': [T+1], 'argmax_ok': [T+1]}.
    """
    import torch
    T1 = ex.targets.shape[0]
    results = [None]*len(window_sets)
    by_size = {}
    for i, windows in enumerate(window_sets):
        by_size.setdefault(len(windows), []).append(i)
    with torch.inference_mode():
        for nwin, members in sorted(by_size.items()):
            length = ex.teacher.shape[1]-PATCHES+4*nwin
            batch = max(1, token_budget//length)
            for start in range(0, len(members), batch):
                chunk = members[start:start+batch]
                keep = torch.tensor([keep_index(ex, window_sets[i]) for i in chunk], device=h.device)
                hb = _run_layers(model.model.layers[boundary:], h[0][keep], ex.positions[0][keep])
                logits = model.lm_head(model.model.norm(hb[:, -T1:, :])).float()
                logprobs = logits.log_softmax(-1).gather(-1, ex.targets.view(1, T1, 1).expand(len(chunk), T1, 1))[..., 0]
                ok = logits.argmax(-1) == ex.targets[None]
                for row, i in enumerate(chunk):
                    results[i] = dict(logprobs=logprobs[row].tolist(), argmax_ok=ok[row].tolist())
    return results


def window_features(h, ex):
    """(144, d) mean of each window's 4 visual rows entering the boundary, FP32."""
    visual = h[0, OFFSET:OFFSET+PATCHES].float()
    index = [window_tokens(w) for w in range(NWIN)]
    import torch
    return visual[torch.tensor(index, device=visual.device)].mean(1)


def cosine(features):
    f = features/features.norm(dim=-1, keepdim=True).clamp_min(1e-12)
    return (f@f.T).cpu().numpy().astype(np.float64)


def pertinence(model, h, ex, boundary, check=True):
    """Attention of the last prompt token to each window in layer `boundary`.

    Explicit Q·K with RoPE on the unpruned prompt entering the layer (after its input
    norm), FP32 softmax, averaged over heads, summed over each window's 4 tokens.
    The explicit weights are checked against PyTorch SDPA, as in
    `semantic_groups/build_manifest.py`.
    """
    import torch
    import torch.nn.functional as F
    layer = model.model.layers[boundary]
    attn = layer.self_attn
    helpers = sys.modules[type(attn).__module__]
    n, d = ex.n, attn.head_dim
    with torch.inference_mode():
        x = layer.input_layernorm(h[:, :n])
        q = attn.q_proj(x[:, -1:]).view(1, 1, attn.num_heads, d).transpose(1, 2)
        k = attn.k_proj(x).view(1, n, attn.num_key_value_heads, d).transpose(1, 2)
        v = attn.v_proj(x).view(1, n, attn.num_key_value_heads, d).transpose(1, 2)
        cos, sin = attn.rotary_emb(v, seq_len=n)
        positions = ex.positions[:, :n]
        q, _ = helpers.apply_rotary_pos_emb(q, q, cos, sin, positions[:, -1:])
        _, k = helpers.apply_rotary_pos_emb(k, k, cos, sin, positions)
        k = helpers.repeat_kv(k, attn.num_key_value_groups).float()
        v = helpers.repeat_kv(v, attn.num_key_value_groups).float()
        q = q.float()
        weights = torch.softmax(q@k.transpose(-1, -2)/d**.5, dim=-1)   # (1, H, 1, n)
        if check:
            error = (weights@v-F.scaled_dot_product_attention(q, k, v)).abs().max().item()
            assert error < 5e-5, error
        visual = weights[0, :, 0, OFFSET:OFFSET+PATCHES].mean(0)
        index = torch.tensor([window_tokens(w) for w in range(NWIN)], device=visual.device)
        return visual[index].sum(1).cpu().numpy().astype(np.float64)
