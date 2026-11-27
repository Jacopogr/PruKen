"""Run the locked two-arm study and estimate the paired upper loss bound."""
import argparse
import csv
import json
from pathlib import Path
import sys

from design_ni import HERE, MARGIN, bound
sys.path.insert(0,str(HERE.parent))
from analyze_pairs import score, scoring_check, sha


def report(directory):
    manifest=HERE/"input.json"
    digest=sha(manifest)
    pairs=json.loads(manifest.read_text())["pairs"]
    entries=[e for pair in pairs for e in pair]
    n=json.loads((HERE/"sizing.json").read_text())["n"]
    assert len(pairs)==n and len({e["image_id"] for e in entries})==2*n
    scores={}
    rows=[]
    trunc={}
    scoring_check()
    for arm in ("full","K24"):
        predictions={}
        truncated=0
        for e in entries:
            q=e["question_id"]
            r=json.loads((directory/"records"/f"{q}.json").read_text())
            assert r["question"]==q and r["image"]==e["image_id"] and r["manifest"]==digest
            out=r["arms"][arm]
            assert len(out["ids"])<=128 and (out["ended_eos"] or len(out["ids"])==128)
            predictions[q]=out["text"]
            truncated+=int(not out["ended_eos"])
        scores[arm]=score(entries,predictions)
        trunc[arm]=truncated
    for left,right in pairs:
        a,b=left["question_id"],right["question_id"]
        row=dict(a=a,b=b)
        for arm,s in scores.items():
            row[arm]=int(s[a]==s[b]==1)
            row[arm+"_a"],row[arm+"_b"]=s[a],s[b]
        rows.append(row)
    lost=sum(r["full"]>r["K24"] for r in rows)
    gained=sum(r["full"]<r["K24"] for r in rows)
    upper=bound(lost,gained,n)
    result=dict(n=n,full=sum(r["full"] for r in rows),k24=sum(r["K24"] for r in rows),
                lost=lost,gained=gained,loss_pp=100*(lost-gained)/n,upper95_pp=100*upper,
                margin_pp=100*MARGIN,noninferior=upper<MARGIN,truncated=trunc,
                image_vqa_pct={k:100*sum(s.values())/len(s) for k,s in scores.items()},manifest=digest)
    with (directory/"per_pair.csv").open("w") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    (directory/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=["measure","report"])
    parser.add_argument("directory",type=Path)
    args=parser.parse_args()
    if args.stage=="measure":
        from measure_pairs import measure
        measure(args.directory,HERE/"input.json",{"full":None,"K24":24})
    else:
        report(args.directory)
