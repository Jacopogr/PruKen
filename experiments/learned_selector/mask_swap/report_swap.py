"""Score recipient answers and bootstrap intact allocation blocks within orientation."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np
from design_swap import data, selections, SEEDS, PARENT
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"criterion_budget"))
from analyze import TextVQAAccuracyEvaluator


def contrasts(rows,columns):
    pairs=[(a,b) for a,b in columns]
    values=np.array([[r[a]-r[b] for a,b in pairs] for r in rows])
    rng=np.random.default_rng(2026112605)
    bootstrap=np.zeros((10000,len(pairs)))
    for orientation in sorted({r["orientation"] for r in rows}):
        subset=[i for i,r in enumerate(rows) if r["orientation"]==orientation]
        groups={}
        for i in subset:
            groups.setdefault(rows[i]["block"],[]).append(i)
        totals=np.array([values[g].sum(axis=0) for g in groups.values()])
        sizes=np.array([len(g) for g in groups.values()])
        draws=rng.integers(len(sizes),size=(10000,len(sizes)))
        bootstrap+=(len(subset)/len(rows))*totals[draws].sum(axis=1)/sizes[draws].sum(axis=1)[:,None]
    result={}
    for i,(a,b) in enumerate(pairs):
        delta=values[:,i].round(12)
        result[f"{a}-{b}"]=dict(mean_pp=100*delta.mean(), ci95_pp=(100*np.quantile(bootstrap[:,i],[.025,.975])).tolist(),
                                 improved=int((delta>0).sum()), tied=int((delta==0).sum()),worse=int((delta<0).sum()))
    return result


def report(directory):
    entries,plan,archive=data()
    scorer=TextVQAAccuracyEvaluator()
    rows=[]
    reused=generated=truncated=0
    with (PARENT/"per_image.csv").open() as f:
        historical={r["question"]:r for r in csv.DictReader(f)}
    dest=directory/"records"
    assert {f.stem for f in dest.glob("*.json")}==set(archive)
    for i,e in enumerate(entries,1):
        q=str(e["question_id"])
        p=plan["rows"][q]
        r=json.loads((dest/f"{q}.json").read_text())
        assert (r["question"],r["image"],r["replayed"])==(int(q),e["image_id"],i<=4)
        masks=selections(q,plan,archive)
        outputs=r["outputs"]
        assert masks.keys()==r["indices"].keys() and set(r["indices"].values())==set(range(len(outputs)))
        prior={tuple(v["answer"]["tokens"]):v["answer"] for v in archive[q].values()}
        row=dict(question=q,image=e["image_id"],block=p["block"],orientation=p["orientation"],padding=p["padding"])
        scores=scorer._compute_answer_scores(e["reference_answers"])
        def credit(answer):
            return scores.get(scorer.answer_processor(answer["text"]),0.)
        seen=set()
        for k,m in masks.items():
            a=outputs[r["indices"][k]]
            assert a["tokens"]==m
            key=tuple(m)
            seen.add(key)
            if key in prior: assert a==prior[key]
            row[k]=credit(a)
        assert len(seen)==len(outputs) and r["reused"]==len(seen.intersection(prior))
        reused+=r["reused"]
        generated+=len(outputs)-r["reused"]
        for a in outputs:
            ids=a["ids"]
            assert 1<=len(ids)<=128 and (ids[-1]==2 or len(ids)==128)
            truncated+=int(ids[-1]!=2)
        for s in SEEDS:
            own=archive[q][f"C{s}"]["answer"]
            row[f"own{s}"]=credit(own)
            assert row[f"own{s}"]==float(historical[q][f"C{s}"])
            row[f"overlap{s}"]=len(set(own["tokens"])&set(masks[f"swap{s}"]))/72
        for k in ("own","swap","overlap"):
            row[k]=np.mean([row[f"{k}{s}"] for s in SEEDS])
        row["Random"]=np.mean([credit(archive[q][f"random{j}"]["answer"]) for j in range(3)])
        assert np.isclose(row["Random"],float(historical[q]["Random"]))
        rows.append(row)
    pairs=[("own","swap"),("own","fixed"),("fixed","Random"),("swap","Random")]
    stats=contrasts(rows,pairs+[(f"own{s}",f"swap{s}") for s in SEEDS])
    spans={}
    for row in rows:
        spans.setdefault(row["block"],[]).append(row["padding"])
    close=[r for r in rows if np.ptp(spans[r["block"]])<=.05]
    means={k:100*np.mean([r[k] for r in rows]) for k in ("own","swap","fixed","Random")}
    result=dict(n=len(rows),blocks=len(spans),score_pct=means,contrasts=stats,
                close_matching=dict(n=len(close),**contrasts(close,[("own","swap")])),
                mask_overlap_pct=100*np.mean([r["overlap"] for r in rows]),
                padding_gap_pp=plan["padding_gap_pp"],reused=reused,generated=generated,truncated=truncated)
    with (directory/"per_image.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (directory/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    lines=["# Scambio di maschere a K3/72","",f"{len(rows)} immagini su TextVQA, {len(spans)} blocchi di scambio.","",
           "| Maschera | Score (%) |","|---|---:|"]
    for k,v in means.items(): lines.append(f"| {k} | {v:.2f} |")
    lines+=["","| Contrasto | Differenza (pp) | IC 95% per blocchi |","|---|---:|---:|"]
    for a,b in pairs:
        d=stats[f"{a}-{b}"]
        lo,hi=d["ci95_pp"]
        lines.append(f"| {a} − {b} | {d['mean_pp']:+.2f} | [{lo:+.2f}, {hi:+.2f}] |")
    (directory/"RESULTS.md").write_text("\n".join(lines)+"\n")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("directory",type=Path)
    report(cli.parse_args().directory)
