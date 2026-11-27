"""Independent audit and paired analysis of the held-out predictions."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent / "criterion_budget"))
from analyze import paired, TextVQAAccuracyEvaluator
from study import FULL, SEEDS, TEACHERS, percentiles, random_mask, top


def spearman(pred, ref):
    x,y = percentiles(pred),percentiles(ref)
    if np.ptp(x)==0 or np.ptp(y)==0:
        return None
    return float(np.corrcoef(x,y)[0,1])


def analyze(directory):
    entries = json.loads((HERE/"input.json").read_text())["examples"]
    qids = {str(e["question_id"]) for e in entries}
    assert len(qids)==len({e["image_id"] for e in entries})==400
    for name in ("predictions","teachers"):
        assert {p.stem for p in (directory/name).glob("*.json")} == qids
    scor = TextVQAAccuracyEvaluator()
    rows = []
    learn = [f"{t}{s}" for s in SEEDS for t in TEACHERS]
    controls = ["random0","random1","random2","DivPrune","full"]
    truncated = 0
    for e in entries:
        q = e["question_id"]
        r = json.loads((directory/"predictions"/f"{q}.json").read_text())
        teachers = json.loads((directory/"teachers"/f"{q}.json").read_text())
        assert (r["image"],r["question"]) == (e["image_id"],q)
        assert set(r["arms"])==set(learn+controls) and set(teachers)==set(TEACHERS)
        scores = scor._compute_answer_scores(e["reference_answers"])
        row = dict(image=e["image_id"],question=q)
        for name, arm in r["arms"].items():
            ans = arm["answer"]
            tokens = ans["tokens"]
            assert tokens==sorted(set(tokens)) and set(tokens).issubset(FULL)
            assert len(tokens)==(576 if name=="full" else 72)
            if name.startswith("random"):
                assert tokens==random_mask(q,int(name[-1]))
            ids = ans["ids"]
            assert 1<=len(ids)<=128 and (ids[-1]==2 or len(ids)==128)
            truncated += int(ids[-1]!=2)
            row[name] = scores.get(scor.answer_processor(ans["text"]),0.)
            row[name+"_ms"] = 1000*(r["setup_seconds"]+arm["policy_decode_seconds"])
            if name in learn:
                pred = arm["ranking"]
                assert top(pred)==tokens
                ref = teachers[name[0]]
                row[name+"_rho"] = spearman(pred,ref)
                row[name+"_overlap"] = len(set(tokens)&set(top(ref)))/72
        for prefix,arms in [("B",[f"B{s}" for s in SEEDS]),("C",[f"C{s}" for s in SEEDS]),("Random",controls[:3])]:
            for suffix in ("","_ms"):
                row[prefix+suffix] = np.mean([row[a+suffix] for a in arms])
        rows.append(row)
    keys = ["B","C","Random","DivPrune","full"]
    vector = lambda key: np.array([row[key] for row in rows],dtype=float)
    draws = np.random.default_rng(2026112603).integers(len(rows),size=(10000,len(rows)))
    def contrast(left,right):
        return paired(np.round(vector(left)-vector(right),12),draws)
    result = dict(images=len(rows),training=784,truncated=truncated,
                  primary=contrast("C","B"),per_seed={s:contrast(f"C{s}",f"B{s}") for s in SEEDS},
                  controls={f"{a}-{b}":contrast(a,b) for a in TEACHERS for b in ("Random","DivPrune")},
                  score_pct={k:100*vector(k).mean() for k in keys},
                  mean_ms={k:vector(k+"_ms").mean() for k in keys})
    rank = {}
    for t in TEACHERS:
        rho = np.stack([vector(f"{t}{s}_rho") for s in SEEDS])
        rank[t] = dict(rho=float(np.nanmean(rho)) if np.isfinite(rho).any() else None,
                       undefined=int((~np.isfinite(rho)).sum()),
                       overlap=float(np.mean([vector(f"{t}{s}_overlap") for s in SEEDS])))
    result["imitation"] = rank
    (directory/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    with (directory/"per_image.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    primary = result["primary"]
    lo,hi = primary["ci95_pp"]
    lines = ["# Selettori appresi a K3/72", "",
             f"400 immagini nuove su TextVQA con OCR. C meno B, media sui tre seed: {primary['mean_pp']:+.2f} pp, IC 95% [{lo:+.2f}, {hi:+.2f}].",
             "", "| Metodo | Score (%) | Tempo medio per immagine (ms) |","|---|---:|---:|"]
    lines += [f"| {k} | {result['score_pct'][k]:.2f} | {result['mean_ms'][k]:.1f} |" for k in keys]
    (directory/"RESULTS.md").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("directory",type=Path)
    analyze(cli.parse_args().directory)
