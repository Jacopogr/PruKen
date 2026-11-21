"""Measure four first-layer access patterns and the physical pre-block pruning reference."""
import argparse
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'prompt_read'))
from experiment import condition, embed_prompt, load_runtime
from design_mask import MANIFEST, digest, read
from routes import check_routes, restrict_access

ARMS={'ordinary':(False,False),'prompt_blocked':(True,False),'answer_blocked':(False,True),'both_blocked':(True,True)}
FOCUS=(34809,34983,35678)


def measure_manifest(run,p,manifest_path):
    import torch
    manifest=read(manifest_path)
    engine,tokenizer,processor,evaluator,dtype,models=load_runtime(p,manifest['seed'])
    dest=run/p
    dest.mkdir()
    audit=[]
    with (dest/'conditions.jsonl').open('w') as out,torch.inference_mode():
        for e in manifest['examples']:
            q=e['question_id']
            embeds=embed_prompt(e,engine.model,tokenizer,processor,dtype)
            cont=engine.model.model.embed_tokens(torch.tensor([[e['reference_token_ids'][0]]],device=embeds.device))
            def evaluate(boundary):
                return condition(engine,embeds,[],e,tokenizer,evaluator,manifest['max_new_tokens'],boundary)
            physical=evaluate(0)
            def save(arm,row):
                print(json.dumps(dict(question=q,image=e['image_id'],arm=arm,**row)),file=out,flush=True)
            save('physical_k0',physical)
            first_logits={}
            for arm,(pb,ab) in ARMS.items():
                logits,error=check_routes(engine,embeds,cont,pb,ab)
                first_logits[arm]=logits
                with restrict_access(engine,embeds.shape[1],pb,ab):
                    row=evaluate(1)
                assert row['ids'][0]==int(logits.argmax())
                save(arm,row)
                audit.append(dict(question=q,arm=arm,max_cache_logit_error=error))
            assert torch.equal(first_logits['ordinary'],first_logits['answer_blocked'])
            assert torch.equal(first_logits['prompt_blocked'],first_logits['both_blocked'])
            print(p,q,'complete',flush=True)
    (dest/'audit.json').write_text(json.dumps(dict(job=os.environ['PBS_JOBID'],precision=p,torch=torch.__version__,
        models=models,backend=type(engine.model.model.layers[0].self_attn).__name__,checks=audit,
        manifest_sha256=digest(manifest_path)),indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('run',type=Path)
    parser.add_argument('precision',choices=('fp32','fp16'))
    a=parser.parse_args()
    assert digest(MANIFEST)==read(HERE.parent/'first_block/selection.json')['manifest_sha256']
    measure_manifest(a.run,a.precision,MANIFEST)
