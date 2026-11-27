"""Within-image crossover for two TextVQA questions using the frozen C selectors."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np
import torch

from cohort_questions import HERE,PARENT,sha
sys.path.insert(0,str(HERE.parent))
from learn import Engine, Selector, features, generate, prepare, top, wm, write_record
from study import SEEDS
from m4c_evaluator import TextVQAAccuracyEvaluator


def masks_for(ex,span,model,models):
    h=wm._run_layers(model.model.layers[:3],ex.embeds,ex.positions[:,:ex.n])
    v,q=features(h,span)
    return {s:top(net(v[None],q[None])[0].tolist()) for s,net in models.items()}


@torch.inference_mode()
def measure(out):
    manifest=HERE/"input.json"
    data=json.loads(manifest.read_text())
    tokenizer,model,processor,_=wm.load()
    engine=Engine(model)
    models={}
    for seed in SEEDS:
        name=f"C{seed}"
        p=PARENT/f"{name}.pt"
        assert sha(p)==data["checkpoints"][name]
        ckpt=torch.load(p,map_location="cpu")
        assert ckpt["teacher"]=="C" and ckpt["seed"]==seed
        net=Selector(model.config.hidden_size)
        net.load_state_dict(ckpt["state"])
        models[seed]=net.cuda().eval()
    # Exact replay of the original on-line masks and answer IDs before the new cohort.
    for e in json.loads((HERE.parent/"input.json").read_text())["examples"][:2]:
        ex,span=prepare(e,tokenizer,model,processor)
        masks=masks_for(ex,span,model,models)
        stored=json.loads((PARENT/"predictions"/f"{e['question_id']}.json").read_text())
        for seed in SEEDS:
            assert generate(engine,tokenizer,ex,3,masks[seed])==stored["arms"][f"C{seed}"]["answer"]
    scorer=TextVQAAccuracyEvaluator()
    records=out/"records"
    records.mkdir(exist_ok=True)
    for idx,pair in enumerate(data["pairs"],1):
        entries=pair["sides"]
        prepared=[prepare(e,tokenizer,model,processor) for e in entries]
        masks=[masks_for(ex,span,model,models) for ex,span in prepared]
        sides=[]
        for i,(ex,_) in enumerate(prepared):
            cache={}
            arms={}
            e=entries[i]
            score=scorer._compute_answer_scores(e["reference_answers"])
            for seed in SEEDS:
                for name,mask in (("own",masks[i][seed]),("swap",masks[1-i][seed])):
                    assert len(set(mask))==len(mask)==72
                    key=tuple(mask)
                    if key not in cache:
                        answer=generate(engine,tokenizer,ex,3,mask)
                        cache[key]=dict(answer=answer,score=score.get(scorer.answer_processor(answer["text"]),0.))
                    arms[f"{name}{seed}"]=cache[key]
            sides.append(dict(question=e["question_id"],arms=arms))
        write_record(records/f"{pair['image']}.json",dict(image=pair["image"],sides=sides))
        if idx%25==0: print(idx,flush=True)


def report(out):
    manifest=HERE/"input.json"
    rows=[]
    truncated=0
    for p in json.loads(manifest.read_text())["pairs"]:
        sides=json.loads((out/"records"/f"{p['image']}.json").read_text())["sides"]
        assert [s["question"] for s in sides]==[e["question_id"] for e in p["sides"]]
        row=dict(image=p["image"],distinct_ocr=p["distinct_ocr"])
        overlap=[]
        for s in SEEDS:
            own,swap=[],[]
            for i,side in enumerate(sides):
                a=side["arms"][f"own{s}"]
                b=side["arms"][f"swap{s}"]
                assert b["answer"]["tokens"]==sides[1-i]["arms"][f"own{s}"]["answer"]["tokens"]
                own.append(a["score"])
                swap.append(b["score"])
                truncated+=sum(v["answer"]["ids"][-1]!=2 for v in (a,b))
            overlap.append(len(set(a["answer"]["tokens"])&set(b["answer"]["tokens"]))/72)
            row[f"own{s}"]=np.mean(own)
            row[f"swap{s}"]=np.mean(swap)
        row.update(own=np.mean([row[f"own{s}"] for s in SEEDS]),swap=np.mean([row[f"swap{s}"] for s in SEEDS]),
                   overlap=np.mean(overlap),same_masks=int(sum(v==1 for v in overlap)))
        rows.append(row)
    result={}
    for name,subset in (("all",rows),("distinct_ocr",[r for r in rows if r["distinct_ocr"]])):
        if not subset:
            result[name]=dict(n=0)
            continue
        own,swap=[np.array([r[k] for r in subset]) for k in ("own","swap")]
        delta=np.round(own-swap,12)
        rng=np.random.default_rng(2026112705)
        boot=delta[rng.integers(len(delta),size=(10000,len(delta)))].mean(1)
        result[name]=dict(n=len(subset),own_pct=100*own.mean(),swap_pct=100*swap.mean(),
            change_pp=100*delta.mean(),ci95_pp=(100*np.quantile(boot,[.025,.975])).tolist(),
            improved=int((delta>0).sum()),tied=int((delta==0).sum()),worse=int((delta<0).sum()),
            mask_overlap_pct=100*np.mean([r["overlap"] for r in subset]),
            identical_mask_seed_pairs=sum(r["same_masks"] for r in subset))
    result.update(manifest=sha(manifest),truncated_arm_instances=truncated)
    write_record(out/"summary.json",result)
    with (out/"per_image.csv").open("w") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(result)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=["measure","report"])
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    (measure if args.stage=="measure" else report)(args.out)
