"""TextVQA-400 full-model baseline, adapted from the verified textvqa200 runner.

Only the path and sample size differ; the textvqa200 runner and evidence remain unchanged.
"""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[2]
os.environ.setdefault('HF_HOME', str(root/'artifacts/hf-cache'))
sys.path.insert(0, str(root/'third_party/information-horizon'))
p = argparse.ArgumentParser()
p.add_argument('--method', choices=['full', 'divprune', 'divprune_random'], required=True)
p.add_argument('--seed', type=int, default=0)
p.add_argument('--output', required=True)
args = p.parse_args()
assert os.environ.get('PBS_JOBID'), 'GPU execution requires a PBS allocation'
for key in ['SAVE_NUM_LIST','PRUNED_LAYER_LIST','METHOD_PRE','PRUNE_STG','METHOD_LLM','SIZE','X','Y','DATASET']:
    os.environ.pop(key, None)
if args.method == 'divprune':
    os.environ.update(SAVE_NUM_LIST='[284]', PRUNED_LAYER_LIST='[0]', METHOD_PRE='DivPrune')
elif args.method == 'divprune_random':
    os.environ.update(SAVE_NUM_LIST='[284, 38]', PRUNED_LAYER_LIST='[0, 20]', METHOD_PRE='DivPrune', PRUNE_STG='random_prune')
import numpy as np
import torch
from PIL import Image
from llava.model.language_model.llava_llama import LlavaConfig
from llava.model.builder import load_pretrained_model
from llava.constants import IMAGE_TOKEN_INDEX, DEFAULT_IMAGE_TOKEN
from llava.conversation import conv_templates
from llava.mm_utils import tokenizer_image_token, process_images
from llava.eval.eval_textvqa import prompt_processor, eval_single
from llava.eval.m4c_evaluator import TextVQAAccuracyEvaluator

out = Path(args.output)
out.mkdir(parents=True, exist_ok=False)
def dump(name, obj):
    (out/name).write_text(json.dumps(obj, indent=2)+'\n')
def seed():
    random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed); torch.cuda.manual_seed_all(args.seed)
seed()
torch.backends.cuda.matmul.allow_tf32 = False
torch.backends.cudnn.allow_tf32 = False
torch.backends.cudnn.benchmark = False
torch.backends.cudnn.deterministic = True
assert torch.cuda.get_device_capability(0)[0] >= 8
models = json.loads((root/'artifacts/models.json').read_text())
path = models['liuhaotian/llava-v1.5-7b']['path']
config = LlavaConfig.from_pretrained(path)
config.mm_vision_tower = models['openai/clip-vit-large-patch14-336']['path']
config.pruned_config = None if args.method == 'full' else dict(K=-1, image_token_start_index=35,
    image_token_length=576, max_num_trunction=576)
image_manifest = json.loads((root/'experiments/textvqa400/subset.json').read_text())
for item in image_manifest['examples']:
    data = (root/'artifacts/textvqa400/images'/(item['image_id']+'.jpg')).read_bytes()
    assert hashlib.sha256(data).hexdigest() == item['image_sha256']
torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
t0 = time.perf_counter()
tokenizer, model, processor, context = load_pretrained_model(path, None, 'llava-v1.5-7b',
    device_map='cuda:0', attn_implementation='flash_attention_2', config=config)
model.eval()
torch.cuda.synchronize()
load_seconds = time.perf_counter()-t0
load_peak = torch.cuda.max_memory_allocated()
assert all(p.device.type == 'cuda' for p in model.parameters())
assert not getattr(model.config, 'mm_use_im_start_end', False)
trace = {}
selected = {}
original_divprune = model.DivPrune
def audited_divprune(*a, **kw):
    indices, matrix = original_divprune(*a, **kw)
    selected['divprune'] = indices.clone()
    return indices, matrix
model.DivPrune = audited_divprune
original_sample = random.sample
def audited_sample(population, k):
    indices = original_sample(population, k)
    selected['random'] = indices
    return indices
random.sample = audited_sample
def hook(i):
    def record(module, positional, kwargs):
        n = positional[0].shape[1]
        if n > 1: trace[i] = n
    return record
handles = [layer.register_forward_pre_hook(hook(i), with_kwargs=True) for i, layer in enumerate(model.model.layers)]
rows = [json.loads(x) for x in (root/'artifacts/textvqa400/subset.jsonl').read_text().splitlines()]
manifest = json.loads((root/'experiments/textvqa400/subset.json').read_text())
assert len(rows) == manifest['count'] == 400
assert hashlib.sha256((root/'artifacts/textvqa400/subset.jsonl').read_bytes()).hexdigest() == manifest['subset_sha256']
assert hashlib.sha256((root/'artifacts/TextVQA_0.5.1_val.json').read_bytes()).hexdigest() == manifest['annotation_sha256']
annotations = json.loads((root/'artifacts/TextVQA_0.5.1_val.json').read_text())['data']
lookup = {(x['image_id'],x['question'].lower()):x for x in annotations}
evaluator = TextVQAAccuracyEvaluator()

def prepare(row):
    conv = conv_templates['vicuna_v1'].copy()
    conv.append_message(conv.roles[0], DEFAULT_IMAGE_TOKEN+'\n'+row['text'])
    conv.append_message(conv.roles[1], None)
    prompt = conv.get_prompt()
    ids = tokenizer_image_token(prompt, tokenizer, IMAGE_TOKEN_INDEX, return_tensors='pt').unsqueeze(0).cuda()
    offsets = (ids[0] == IMAGE_TOKEN_INDEX).nonzero().flatten().tolist()
    assert offsets == [35], f'Fixed upstream offsets invalid: {offsets}'
    with Image.open(root/'artifacts/textvqa400/images'/row['image']) as image:
        image = image.convert('RGB'); size = image.size
        pixels = process_images([image], processor, model.config).to(device='cuda', dtype=torch.float16)
    assert model.get_vision_tower().num_patches == 576
    return ids, pixels, size, prompt

def generate(ids, pixels, size):
    with torch.inference_mode():
        return model.generate(ids, images=pixels, image_sizes=[size], do_sample=False,
                              num_beams=1, max_new_tokens=128, use_cache=True)

# One complete warm-up, excluded from both timing and peak inference memory.
ids, pixels, size, _ = prepare(rows[0])
generate(ids, pixels, size); torch.cuda.synchronize(); seed()
results = []
with (out/'answers.jsonl').open('w') as answers, (out/'per_example.jsonl').open('w') as records:
    for index, row in enumerate(rows):
        t0 = time.perf_counter()
        ids, pixels, size, prompt = prepare(row)
        torch.cuda.synchronize()
        prep = time.perf_counter()-t0
        trace.clear(); selected.clear(); torch.cuda.reset_peak_memory_stats()
        t0 = time.perf_counter()
        output = generate(ids, pixels, size)
        torch.cuda.synchronize()
        elapsed = time.perf_counter()-t0
        text = tokenizer.batch_decode(output, skip_special_tokens=True)[0].strip()
        # Teacher-forcing reference = the exact generated ids. Re-tokenizing `text` can split
        # it differently (e.g. the leading-space piece), changing the "first answer token".
        output_ids = output[0].tolist()
        reference_ids = output_ids[1:] if output_ids[:1] == [tokenizer.bos_token_id] else output_ids[:]
        while reference_ids and reference_ids[-1] in (tokenizer.eos_token_id, tokenizer.pad_token_id):
            reference_ids.pop()
        assert tokenizer.decode(reference_ids, skip_special_tokens=True).strip() == text
        retokenized_ids = tokenizer(text, add_special_tokens=False).input_ids
        ntext = ids.shape[1]-1
        expected = {i:ntext+(576 if args.method=='full' else (284 if args.method=='divprune' or i<20 else 38)) for i in range(32)}
        assert trace == expected, (trace, expected)
        kept = {}
        if args.method != 'full':
            kept = dict(divprune=selected['divprune'].tolist())
            assert len(set(kept['divprune'])) == 284 and all(0 <= x < 576 for x in kept['divprune'])
        if args.method == 'divprune_random':
            kept['random'] = selected['random']
            # Stage two indexes the spatially sorted survivors, not DivPrune selection order.
            kept['random_original_patches'] = [sorted(kept['divprune'])[i] for i in kept['random']]
            assert len(set(kept['random'])) == 38 and all(0 <= x < 284 for x in kept['random'])
        gt = lookup[(row['question_id'],prompt_processor(row['text']))]
        score = evaluator.eval_pred_list([dict(pred_answer=text, gt_answers=gt['answers'])])
        answer = dict(question_id=row['question_id'], prompt=row['text'], text=text,
                      answer_id=f'{args.method}-{args.seed}-{index}', model_id='llava-v1.5-7b', metadata={})
        answers.write(json.dumps(answer)+'\n'); answers.flush()
        results.append(dict(index=index, question_id=gt['question_id'], image_id=row['question_id'],
            score=score, inference_seconds=elapsed, preprocessing_seconds=prep,
            output_tokens=output.numel(), output_ids=output_ids, reference_ids=reference_ids,
            retokenized_ids=retokenized_ids, retokenization_matches=retokenized_ids == reference_ids,
            peak_allocated_bytes=torch.cuda.max_memory_allocated(),
            peak_reserved_bytes=torch.cuda.max_memory_reserved(), visual_offset=35,
            prefill_layer_lengths=trace.copy(), kept_indices=kept, rendered_prompt=prompt))
        records.write(json.dumps(results[-1])+'\n'); records.flush()
dump('per_example.json', results)
versions = {x:importlib.metadata.version(x) for x in ['torch','torchvision','transformers','flash-attn','numpy','accelerate']}
dump('summary.json', dict(method=args.method, seed=args.seed, count=len(results),
    accuracy=sum(x['score'] for x in results)/len(results), load_seconds=load_seconds,
    load_peak_allocated_bytes=load_peak, inference_seconds=sum(x['inference_seconds'] for x in results),
    peak_allocated_bytes=max(x['peak_allocated_bytes'] for x in results), versions=versions,
    gpu=torch.cuda.get_device_name(), gpu_memory_bytes=torch.cuda.get_device_properties(0).total_memory,
    pruning=dict(layers=[] if args.method=='full' else [0] if args.method=='divprune' else [0,20],
                 retained=[] if args.method=='full' else [284] if args.method=='divprune' else [284,38]),
    sample_seed=manifest['seed'],
    cuda=torch.version.cuda, models=models, precision='float16, no quantization', attention='flash_attention_2',
    generation=dict(do_sample=False,num_beams=1,max_new_tokens=128), warmup_examples=1,
    pbs_job=os.environ['PBS_JOBID'], subset_sha256=hashlib.sha256((root/'artifacts/textvqa400/subset.jsonl').read_bytes()).hexdigest()))
(out/'pip-freeze.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True))
eval_single(str(root/'artifacts/TextVQA_0.5.1_val.json'), str(out/'answers.jsonl'))
