"""Matched eager-attention intervention, using the original retained-token decoder engine."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
import os
from pathlib import Path
import sys

from design_mask import HERE, MANIFEST, ROOT, digest, patches, read, subsets
from masking import block_read, probe

os.environ.setdefault('HF_HOME',str(ROOT/'artifacts/hf-cache'))
sys.path.insert(0,str(ROOT/'third_party/information-horizon'))
sys.path.insert(0,str(ROOT/'experiments/measurement_validity'))
sys.path.insert(0,str(ROOT/'experiments/measurement_confirmation'))
from engine import Engine
from variants import summarize


def groups(cases):
    # The block is fixed as subsets of the retained target vary. Deduplicate identical interventions.
    by_block=defaultdict(set)
    for c in cases:
        sets={tuple(s) for s in subsets(c['target'])}
        for blocked in ((),tuple(c['target']),tuple(c['control']['windows'])):
            by_block[blocked].update(sets)
    return by_block


def condition(engine, embeds, keep, entry, tokenizer, evaluator, limit, boundary=1):
    import torch
    from transformers.cache_utils import DynamicCache
    n=embeds.shape[1]
    pos=torch.arange(n,device='cuda')[None]
    cache=DynamicCache()
    current=engine.forward(embeds,pos,boundary,keep,cache=cache)
    ids=[]
    for i in range(limit):
        token=int(current[0,0].argmax())
        ids.append(token)
        if token==tokenizer.eos_token_id or i+1==limit:
            break
        next_embed=engine.model.model.embed_tokens(torch.tensor([[token]],device='cuda'))
        current=engine.forward(next_embed,torch.tensor([[n+i]],device='cuda'),boundary,keep,cache=cache,prefill=False)
    del cache
    text=tokenizer.decode(ids,skip_special_tokens=True).strip()
    def score(answer):
        return evaluator.eval_pred_list([dict(pred_answer=answer,gt_answers=entry['reference_answers'])])
    variants=[]
    for v in entry['answer_variants']:
        tokens=tokenizer.encode(v['text'],add_special_tokens=False)+[tokenizer.eos_token_id]
        assert tokens==v['token_ids'] and score(v['text'])==v['textvqa_weight']
        vt=torch.tensor(tokens,device='cuda')
        x=torch.cat([embeds,engine.model.model.embed_tokens(vt[:-1][None])],dim=1)
        logits=engine.forward(x,torch.arange(x.shape[1],device='cuda')[None],boundary,keep,last=len(tokens))
        logps=logits.log_softmax(-1)[0].gather(1,vt[:,None]).flatten().tolist()
        assert all(math.isfinite(t) and t<=0 for t in logps)
        variants.append(dict(**v,logps=logps))
    mass=math.exp(summarize(variants)['variant_log_weighted_mass'])
    assert 0<=mass<=1.00001
    return dict(score=round(score(text),10),text=text,ids=ids,mass=mass,
                variant_logps=[v['logps'] for v in variants],truncated=ids[-1]!=tokenizer.eos_token_id)


def load_runtime(precision, seed):
    import torch
    from llava.model.language_model.llava_llama import LlavaConfig
    from llava.model.builder import load_pretrained_model
    from llava.eval.m4c_evaluator import TextVQAAccuracyEvaluator
    assert os.environ['PBS_JOBID'] and torch.cuda.device_count()==1
    for name in ['SAVE_NUM_LIST','PRUNED_LAYER_LIST','METHOD_PRE','PRUNE_STG','METHOD_LLM','SIZE','X','Y','DATASET']:
        os.environ.pop(name,None)
    torch.manual_seed(seed)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    torch.backends.cudnn.benchmark=False
    dtype={'fp32':torch.float32,'fp16':torch.float16}[precision]
    models=read(ROOT/'artifacts/models.json')
    path=models['liuhaotian/llava-v1.5-7b']['path']
    cfg=LlavaConfig.from_pretrained(path)
    cfg.pruned_config=None
    cfg.mm_vision_tower=models['openai/clip-vit-large-patch14-336']['path']
    tokenizer,model,processor,_=load_pretrained_model(path,None,'llava-v1.5-7b',config=cfg,
        device_map='cuda:0',attn_implementation='eager')
    if precision=='fp32':
        model.float()
    model.eval()
    engine=Engine(model)
    evaluator=TextVQAAccuracyEvaluator()
    return engine,tokenizer,processor,evaluator,dtype,models


def embed_prompt(e, model, tokenizer, processor, dtype):
    import torch
    from PIL import Image
    from llava.constants import IMAGE_TOKEN_INDEX
    from llava.conversation import conv_templates
    from llava.mm_utils import tokenizer_image_token,process_images
    conv=conv_templates['vicuna_v1'].copy()
    conv.append_message(conv.roles[0],'<image>\n'+e['prompt'])
    conv.append_message(conv.roles[1],None)
    ids=tokenizer_image_token(conv.get_prompt(),tokenizer,IMAGE_TOKEN_INDEX,return_tensors='pt')[None].cuda()
    assert (ids[0]==IMAGE_TOKEN_INDEX).nonzero().flatten().tolist()==[35]
    image=ROOT/e['image_path']
    assert hashlib.sha256(image.read_bytes()).hexdigest()==e['image_sha256']
    with Image.open(image) as im:
        size=im.size
        pixels=process_images([im.convert('RGB')],processor,model.config).to('cuda',dtype)
    embeds=model.prepare_inputs_labels_for_multimodal(ids,None,None,None,None,pixels,image_sizes=[size])[4]
    return embeds


def main(run,precision):
    import torch
    selection=read(HERE/'selection.json')
    assert digest(MANIFEST)==selection['examples_sha256']
    m=read(MANIFEST)
    engine,tokenizer,processor,evaluator,dtype,models=load_runtime(precision,m['seed'])
    model=engine.model
    dest=run/precision
    dest.mkdir()
    probes=[]
    total=0
    with torch.inference_mode(),(dest/'conditions.jsonl').open('w') as stream:
        for e in m['examples']:
            q=e['question_id']
            cases=[c for c in selection['cases'] if c['question']==q]
            embeds=embed_prompt(e,model,tokenizer,processor,dtype)
            extra=model.model.embed_tokens(torch.tensor([[e['reference_token_ids'][0]]],device='cuda'))
            for blocked,retained in groups(cases).items():
                keys=patches(blocked)
                if keys:
                    checks=probe(engine,embeds,extra,keys)
                    probes.append(dict(question=q,blocked=blocked,**checks))
                with block_read(engine,keys,embeds.shape[1]):
                    for ws in sorted(retained,key=lambda s:(len(s),s)):
                        r=condition(engine,embeds,patches(ws),e,tokenizer,evaluator,m['max_new_tokens'])
                        stream.write(json.dumps(dict(question=q,blocked=blocked,retained=ws,**r))+'\n')
                        total+=1
                stream.flush()
            print(f'{precision} question {q} complete; {total} conditions',flush=True)
    (dest/'complete.json').write_text(json.dumps(dict(job=os.environ['PBS_JOBID'],precision=precision,requested_backend='eager',backend=type(model.model.layers[0].self_attn).__name__,
            selection_sha256=digest(HERE/'selection.json'),models=models,torch=torch.__version__,gpu=torch.cuda.get_device_name(0),
            conditions=total,checks=probes),indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('run',type=Path)
    parser.add_argument('precision',choices=('fp32','fp16'))
    args=parser.parse_args()
    main(args.run,args.precision)
