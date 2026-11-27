"""Freeze the allocation using geometry and archived masks, without using answer scores."""
import hashlib
import json
from pathlib import Path
import random
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from study import ROOT, SEEDS, cohorts, top

PARENT = ROOT / "artifacts/learned-selector/665698.hpc3-head1.unitn.it"
MANIFEST = HERE.parent / "input.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def old(e, pair):
    path = PARENT / "predictions" / f"{e['question_id']}.json"
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == pair["parent_sha"]
    record = json.loads(data)
    assert (record["question"],record["image"]) == (e["question_id"],e["image_id"])
    return record["arms"]


def freeze():
    train, entries = cohorts()
    fixed = top(np.mean([target[1] for _,target in train],axis=0))
    rng = random.Random(2026112604)
    rows = {}
    for e in entries:
        q = str(e["question_id"])
        with Image.open(ROOT/e["image_path"]) as im:
            w,h = im.size
        orientation = "landscape" if w>h else "portrait" if w<h else "square"
        rows[q] = dict(image=e["image_id"], orientation=orientation, padding=1-min(w,h)/max(w,h),
                       parent_sha=digest(PARENT/"predictions"/f"{q}.json"), donors={})
    for ori in sorted({r["orientation"] for r in rows.values()}):
        ids = [q for q in rows if rows[q]["orientation"]==ori]
        rng.shuffle(ids)
        ids.sort(key=lambda q:rows[q]["padding"])
        for start in range(0,len(ids),4):
            group = ids[start:start+4]
            assert len(group) in (2,4)
            rng.shuffle(group)
            block = f"{ori}-{start//4}"
            for i,q in enumerate(group):
                rows[q]["block"] = block
                for j,s in enumerate(SEEDS,1):
                    rows[q]["donors"][str(s)] = group[(i+(j if len(group)==4 else 1))%len(group)]
    gaps = []
    for s in SEEDS:
        donors = []
        for q,r in rows.items():
            d=r["donors"][str(s)]
            assert q!=d and r["block"]==rows[d]["block"]
            donors.append(d)
            gaps.append(abs(r["padding"]-rows[d]["padding"]))
        assert set(donors)==set(rows)
    plan=dict(manifest=digest(MANIFEST), fixed=fixed, rows=rows,
              padding_gap_pp=dict(mean=100*np.mean(gaps),p95=100*np.quantile(gaps,.95),max=100*max(gaps)))
    dest=HERE/"plan.json"
    if dest.exists():
        assert json.loads(dest.read_text()) == plan
    else:
        dest.write_text(json.dumps(plan,indent=2)+"\n")
    print(len(rows),len({r["block"] for r in rows.values()}),plan["padding_gap_pp"])


def data():
    plan=json.loads((HERE/"plan.json").read_text())
    assert digest(MANIFEST)==plan["manifest"]
    entries=json.loads(MANIFEST.read_text())["examples"]
    archive={str(e["question_id"]):old(e,plan["rows"][str(e["question_id"])]) for e in entries}
    return entries,plan,archive


def selections(q,plan,archive):
    donors=plan["rows"][q]["donors"]
    masks={"fixed":plan["fixed"]}
    for s in SEEDS:
        arm=archive[donors[str(s)]][f"C{s}"]
        assert top(arm["ranking"])==arm["answer"]["tokens"]
        masks[f"swap{s}"]=arm["answer"]["tokens"]
    assert all(len(m)==len(set(m))==72 and sorted(m)==m and 0<=m[0]<=m[-1]<576 for m in masks.values())
    return masks


if __name__ == "__main__":
    freeze()
