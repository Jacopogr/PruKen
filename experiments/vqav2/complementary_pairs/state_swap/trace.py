"""Swap visual vs text residual rows across identical VQAv2 prompts before predicting a divergent token."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np
import torch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from analyze_pairs import EvalAIAnswerProcessor, sha
from measure_pairs import BASE, wm

LAYERS=(3,12,24)
N=160


def canonical(entry):
    normalize=EvalAIAnswerProcessor()
    counts=Counter(normalize(a["answer"]) for a in entry["annotation"]["answers"])
    return min(counts,key=lambda a:(-counts[a],a))


@torch.inference_mode()
def record(pair, tokenizer, model, processor):
    from llava.conversation import conv_templates
    paths=[tokenizer.encode(canonical(e),add_special_tokens=False)+[tokenizer.eos_token_id] for e in pair]
    first=next((i for i,(a,b) in enumerate(zip(*paths)) if a!=b),None)
    if first is None:
        return dict(excluded="identical token paths",paths=paths)
    prefix=paths[0][:first]
    ids=[p[first] for p in paths]
    hidden=[]
    reference=[]
    for e in pair:
        conv=conv_templates["vicuna_v1"].copy()
        conv.append_message(conv.roles[0],"<image>\n"+e["prompt"])
        conv.append_message(conv.roles[1],None)
        ex=wm.prepare_example(tokenizer,model,processor,dict(e,rendered_prompt=conv.get_prompt(),
                              reference_ids=[tokenizer.eos_token_id]),BASE/"images")
        h=ex.embeds
        if prefix:
            shared=model.model.embed_tokens(torch.tensor([prefix],device=h.device))
            h=torch.cat([h,shared],dim=1)
        pos=torch.arange(h.shape[1],device=h.device)[None]
        # Independent native no-cache full forward at the same original positions.
        native=model(inputs_embeds=h,position_ids=pos,use_cache=False).logits[0,-1].float()
        reference.append(native[ids])
        hidden.append(h)
    assert hidden[0].shape==hidden[1].shape
    blocks=model.model.layers
    previous=0
    result={}
    for k in LAYERS:
        hidden=[wm._run_layers(blocks[previous:k],h,pos) for h in hidden]
        conditions={}
        for text,visual in ((0,0),(1,1),(0,1),(1,0)):
            h=hidden[text].clone()
            h[:,35:611]=hidden[visual][:,35:611]
            tail=wm._run_layers(blocks[k:],h,pos)
            logits=model.lm_head(model.model.norm(tail[:,-1:]))[0,0].float()
            error=None
            if text==visual:
                error=(logits[ids]-reference[text]).abs().max().item()
                assert error<=.05,(k,text,error)
            conditions[f"{text}{visual}"]=dict(margin=(logits[ids[0]]-logits[ids[1]]).item(),
                candidate_mass=logits.softmax(-1)[ids].sum().item(),native_error=error)
        result[str(k)]=conditions
        previous=k
    return dict(paths=paths,divergence=first,tokens=ids,layers=result)


def summarize(rows):
    active=[r for r in rows if "layers" in r]
    assert len(rows)==N and active
    curves={}
    gaps=[]
    for k in LAYERS:
        c=[r["layers"][str(k)] for r in active]
        def margins(key):
            return np.array([v[key]["margin"] for v in c])
        a,b,x,y=map(margins,["00","11","01","10"])
        text=(a+x-y-b)/2
        visual=(a+y-x-b)/2
        gaps.append(text-visual)
        curves[k]=dict(text_logit_effect=text.mean(),visual_logit_effect=visual.mean(),
                       full_direction_both=np.mean((a>0)&(b<0)),
                       native_mass=np.mean([z[t]["candidate_mass"] for z in c for t in ("00","11")]),
                       hybrid_mass=np.mean([z[t]["candidate_mass"] for z in c for t in ("01","10")]),
                       max_native_error=max(z[t]["native_error"] for z in c for t in ("00","11")))
    delta=gaps[-1]-gaps[0]
    rng=np.random.default_rng(2026112704)
    boot=delta[rng.integers(len(delta),size=(10000,len(delta)))].mean(1)
    return dict(n=len(active),excluded=N-len(active),effect_change_logit=delta.mean(),
                ci95=np.quantile(boot,[.025,.975]).tolist(),layers=curves)


def main(out):
    manifest=HERE.parent/"confirmation/input.json"
    pairs=json.loads(manifest.read_text())["pairs"][:N]
    tokenizer,model,processor,_=wm.load()
    rows=[]
    with (out/"records.jsonl").open("w") as stream:
        for i,p in enumerate(pairs):
            assert p[0]["prompt"]==p[1]["prompt"]
            row=record(p,tokenizer,model,processor)
            row["questions"]=[e["question_id"] for e in p]
            stream.write(json.dumps(row)+"\n");stream.flush()
            rows.append(row)
            if (i+1)%20==0: print(i+1,flush=True)
    result=dict(manifest=sha(manifest),**summarize(rows))
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    main(parser.parse_args().out)
