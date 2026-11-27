"""Decode only missing recipient-mask pairs. Replay four historical controls."""
import argparse
import json
from pathlib import Path

from design_swap import data, selections
from learn import Engine, generate, prepare, wm, write_record
import torch


@torch.inference_mode()
def measure(directory):
    entries,plan,archive=data()
    tokenizer,model,processor,_=wm.load()
    engine=Engine(model)
    dest=directory/"records"
    dest.mkdir(parents=True,exist_ok=True)
    for i,e in enumerate(entries,1):
        q=str(e["question_id"])
        ex,_=prepare(e,tokenizer,model,processor)
        prior={tuple(v["answer"]["tokens"]):v["answer"] for v in archive[q].values()}
        if i<=4:
            prev=archive[q]["C41"]["answer"]
            assert generate(engine,tokenizer,ex,3,prev["tokens"])==prev
        masks=selections(q,plan,archive)
        outputs=[]
        indices={}
        reused=0
        for m in masks.values():
            key=tuple(m)
            if key in indices:
                continue
            indices[key]=len(outputs)
            if key in prior:
                answer=prior[key]
                reused+=1
            else:
                answer=generate(engine,tokenizer,ex,3,m)
            outputs.append(answer)
        write_record(dest/f"{q}.json",dict(question=int(q),image=e["image_id"],replayed=i<=4,
                     indices={k:indices[tuple(m)] for k,m in masks.items()},outputs=outputs,reused=reused))
        if i%25==0 or i==1:
            print(f"Completed {i}/{len(entries)}",flush=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("directory",type=Path)
    measure(cli.parse_args().directory)
