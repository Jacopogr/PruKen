"""Cross global prompt masking with the exact retained subsets frozen at K0."""
import argparse
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'visual_access'))
from measure import MANIFEST, condition, embed_prompt, load_runtime, read, digest
from routes import restrict_access, check_routes
from design_mask import ROOT, patches, subsets

SELECTION = HERE.parent/'first_block/selection.json'
ACCESS_RUN = read(HERE.parent/'visual_access/results/summary.json')['job']
NORMAL_RUN = read(HERE.parent/'prompt_read/results/summary.json')['run']
ARMS = ('ordinary', 'prompt_blocked')


def design():
    frozen = read(SELECTION)
    assert digest(MANIFEST) == frozen['manifest_sha256']
    retained = {}
    for c in frozen['cases']:
        groups = c['minimum_sets']
        retained[c['question']] = sorted({s for ws in groups for s in subsets(ws)}, key=lambda s:(len(s),s))
    assert len(retained)==7 and sum(map(len,retained.values()))==149
    assert sum(len(c['minimum_sets']) for c in frozen['cases'])==22
    return frozen['cases'],retained


def historical(precision):
    result = {}
    normal = ROOT/'artifacts/window-prompt-read'/NORMAL_RUN/precision
    blocked = ROOT/'artifacts/window-visual-access'/ACCESS_RUN/precision
    assert read(normal/'complete.json')['precision']==read(blocked/'audit.json')['precision']==precision
    assert read(blocked/'audit.json')['manifest_sha256']==digest(MANIFEST)
    for folder,arm_name in ((normal,'ordinary'),(blocked,'prompt_blocked')):
        with (folder/'conditions.jsonl').open() as f:
            for line in f:
                r=json.loads(line)
                if arm_name=='ordinary':
                    if r['blocked']:
                        continue
                    ws=tuple(r['retained'])
                else:
                    if r['arm']!='prompt_blocked':
                        continue
                    ws=()
                key=r['question'],arm_name,ws
                assert key not in result
                result[key]=r
    assert len(result)==156
    return result


def run(directory, precision):
    import torch
    from transformers.cache_utils import DynamicCache
    manifest=read(MANIFEST)
    cases,retained=design()
    prior=historical(precision)
    engine,tokenizer,processor,evaluator,dtype,models=load_runtime(precision,manifest['seed'])
    dest=directory/precision
    dest.mkdir()
    checks=[]
    with torch.inference_mode(),(dest/'conditions.jsonl').open('w') as f:
        for e in manifest['examples']:
            q=e['question_id']
            embeds=embed_prompt(e,engine.model,tokenizer,processor,dtype)
            n=embeds.shape[1]
            cont=engine.model.model.embed_tokens(torch.tensor([[e['reference_token_ids'][0]]],device=embeds.device))
            pos=torch.arange(n+1,device=embeds.device)[None]
            probe_ws=next(c['minimum_sets'][0] for c in cases if c['question']==q)
            for arm_name in ARMS:
                blocked=arm_name=='prompt_blocked'
                _,empty_error=check_routes(engine,embeds,cont,blocked,False)
                with restrict_access(engine,n,blocked,False):
                    # Check masking and downstream pruning together, including one cached answer step.
                    cache=DynamicCache()
                    keep=patches(probe_ws)
                    first=engine.forward(embeds,pos[:,:n],1,keep,cache=cache)
                    second=engine.forward(cont,pos[:,n:],1,keep,cache=cache,prefill=False)
                    with engine.intervention(pos,1,keep):
                        independent=engine.model(inputs_embeds=torch.cat((embeds,cont),1),position_ids=pos,
                                                 use_cache=False,return_dict=True).logits[:,-2:,:].float()
                    error=(torch.cat((first,second),1)-independent).abs().max().item()
                    assert error<=(.001 if precision=='fp32' else .0625),error
                    checks.append(dict(q=q,arm=arm_name,subgroup=probe_ws,retained_logit_error=error,empty_logit_error=empty_error))
                    for ws in retained[q]:
                        row=condition(engine,embeds,patches(ws),e,tokenizer,evaluator,manifest['max_new_tokens'])
                        old=prior.get((q,arm_name,ws))
                        if old is not None:
                            assert row['ids']==old['ids'] and row['score']==old['score'],(precision,q,arm_name,ws)
                            assert abs(row['mass']-old['mass'])<= (.000001 if precision=='fp32' else .002)
                        print(json.dumps(dict(question=q,image=e['image_id'],arm=arm_name,windows=ws,**row)),file=f)
                f.flush()
            print(precision,q,'complete',flush=True)
    (dest/'complete.json').write_text(json.dumps(dict(job=os.environ['PBS_JOBID'],checks=checks,
        manifest_sha256=digest(MANIFEST),selection_sha256=digest(SELECTION),models=models,precision=precision,
        backend=type(engine.model.model.layers[0].self_attn).__name__,torch=torch.__version__),indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('directory',type=Path)
    parser.add_argument('precision',choices=('fp32','fp16'))
    a=parser.parse_args()
    run(a.directory,a.precision)
