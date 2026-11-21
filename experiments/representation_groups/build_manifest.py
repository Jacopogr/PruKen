"""Freeze candidates from projected visual embeddings before scoring any outcome."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault('HF_HOME', str(ROOT / 'artifacts/hf-cache'))
sys.path.insert(0, str(ROOT / 'third_party/information-horizon'))
from selection import SEED, KINDS, select_groups


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--count', type=int, choices=[5, 200], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert os.environ.get('PBS_JOBID'), 'PBS allocation required'
    assert not args.output.exists()
    for key in ['SAVE_NUM_LIST', 'PRUNED_LAYER_LIST', 'METHOD_PRE', 'PRUNE_STG',
                'METHOD_LLM', 'SIZE', 'X', 'Y', 'DATASET']:
        os.environ.pop(key, None)
    import torch
    from PIL import Image
    from llava.model.language_model.llava_llama import LlavaConfig
    from llava.model.builder import load_pretrained_model
    from llava.mm_utils import process_images
    torch.manual_seed(SEED)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    assert torch.cuda.device_count() == 1
    models = json.loads((ROOT / 'artifacts/models.json').read_text())
    path = models['liuhaotian/llava-v1.5-7b']['path']
    config = LlavaConfig.from_pretrained(path)
    config.pruned_config = None
    config.mm_vision_tower = models['openai/clip-vit-large-patch14-336']['path']
    started = time.perf_counter()
    _, model, processor, _ = load_pretrained_model(path, None, 'llava-v1.5-7b',
        config=config, device_map='cuda:0', attn_implementation='flash_attention_2')
    model.eval()
    torch.cuda.synchronize()
    load_seconds = time.perf_counter() - started
    source = ROOT / 'experiments/group_interactions/manifest.json'
    manifest = json.loads(source.read_text())
    manifest['examples'] = manifest['examples'][:args.count]
    manifest['population'] = args.count
    manifest['seed'] = SEED
    manifest['probe_kinds'] = KINDS
    details = dict(seed=SEED, representation='post-mm_projector, pre-decoder boundary 0',
        cosine='FP32 L2 normalization and matrix product of FP16 model embeddings; TF32 disabled',
        groups_per_kind=2, source_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        pbs_job=os.environ['PBS_JOBID'], load_seconds=load_seconds, models=models,
        outcome_blind=True, question_conditioned=False, candidate_seconds=[])
    with torch.inference_mode():
        for example in manifest['examples']:
            started = time.perf_counter()
            image = ROOT / 'artifacts/textvqa200/images' / (example['image_id'] + '.jpg')
            assert hashlib.sha256(image.read_bytes()).hexdigest() == example['image_sha256']
            with Image.open(image) as im:
                pixels = process_images([im.convert('RGB')], processor, model.config).to('cuda', torch.float16)
            features = model.encode_images(pixels)[0]
            assert features.shape == (576, model.config.hidden_size)
            fp32 = features.float()
            norms = fp32.norm(dim=-1, keepdim=True)
            assert (norms > 0).all() and torch.isfinite(fp32).all()
            normalized = fp32 / norms
            cosine = (normalized @ normalized.T).cpu().numpy()
            example['groups'] = select_groups(cosine, example['question_id'])
            example['selection_cosine_sha256'] = hashlib.sha256(cosine.tobytes()).hexdigest()
            details['candidate_seconds'].append(time.perf_counter() - started)
            print(f'Selected question {example["question_id"]}', flush=True)
    manifest['selection'] = details
    args.output.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
