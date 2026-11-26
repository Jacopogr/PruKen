"""Separate the digit and EOS terms of the archived VQAv2 sequence selector."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from metrics import BASE, score
from design import WINDOWS, ranking

PARENT = BASE / "643284.hpc3-head1.unitn.it/main"
MANIFEST = HERE.parent / "input.json"
DIGEST = "fafc5871efbb72c88b0bf22e0f1a4679690326d5e8344ce68574ef5f827a10b1"


def cohort():
    assert hashlib.sha256(MANIFEST.read_bytes()).hexdigest() == DIGEST
    with (PARENT / "per_image.csv").open() as f:
        rows = {int(r["question"]): r for r in csv.DictReader(f)}
    pool = json.loads(MANIFEST.read_text())["main_pool"][:400]
    assert set(rows) == {e["question_id"] for e in pool} and len(rows) == 400
    entries = []
    for e in pool:
        if e["annotation"]["answer_type"] == "number" and e["target_answer"] in list("0123456789"):
            assert e["paths"] == [e["reference_ids"] + [2]] and len(e["reference_ids"]) == 2
            assert e["reference_ids"][0] == 29871
            entries.append(e)
    assert len({e["image_id"] for e in entries}) == len(entries) == 36
    return entries, rows


def old_record(e):
    q = e["question_id"]
    r = json.loads((PARENT / "records" / f"{q}.json").read_text())
    assert (r["question"], r["image"], r["manifest"]) == (q, e["image_id"], DIGEST)
    return r


def top(values):
    assert len(values) == 144 and np.isfinite(values).all()
    return sorted(ranking(values)[:72])


def lookup(old, tokens):
    return next((i for i, arm in enumerate(old["outputs"]) if arm["tokens"] == tokens), None)


def prefix_maps(model, ex, path, wm):
    import torch
    target = torch.tensor(path, device="cuda")
    emb = torch.cat([ex.embeds, model.model.embed_tokens(target[:-1])[None]], dim=1)
    positions = torch.arange(emb.shape[1], device="cuda")[None]
    h = wm._run_layers(model.model.layers[:3], emb, positions)
    size = max(1, min(48, 12000 // (ex.n - 576 + len(path) + 4)))
    prefix, complete = [], []
    for start in range(0, len(WINDOWS), size):
        chunk = WINDOWS[start:start + size]
        keep = torch.tensor([list(range(35)) + [35+t for t in w] + list(range(611, emb.shape[1]))
                             for w in chunk], device="cuda")
        hb = wm._run_layers(model.model.layers[3:], h[0][keep], positions[0][keep])
        logits = model.lm_head(model.model.norm(hb[:, -len(path):])).float()
        terms = logits.log_softmax(-1).gather(-1, target.view(1,-1,1).expand(len(chunk),-1,1)).double()
        prefix.extend(terms[:, :2].sum(1).flatten().tolist())
        complete.extend(terms.sum(1).flatten().tolist())
    return prefix, complete


def measure(directory):
    import torch
    # run.py has sibling modules with the same names as other studies.
    sys.path.insert(0, str(HERE.parents[1] / "criterion_budget"))
    from run import Engine, generate, wm
    tokenizer, model, processor, _ = wm.load()
    from llava.conversation import conv_templates
    engine = Engine(model)
    folder = directory / "records"
    folder.mkdir(parents=True, exist_ok=True)
    with torch.inference_mode():
        for e in cohort()[0]:
            q = e["question_id"]
            old = old_record(e)
            conv = conv_templates["vicuna_v1"].copy()
            conv.append_message(conv.roles[0], "<image>\n" + e["prompt"])
            conv.append_message(conv.roles[1], None)
            ex = wm.prepare_example(tokenizer, model, processor, dict(e, rendered_prompt=conv.get_prompt()), BASE / "images")
            prefix, complete = prefix_maps(model, ex, e["paths"][0], wm)
            err = max(abs(a-b) for a,b in zip(complete, old["maps"]["C"], strict=True))
            assert err < 1e-6 and top(complete) == old["outputs"][old["arms"]["C"]]["tokens"], (q, err)
            tokens = top(prefix)
            reused = lookup(old, tokens)
            output = generate(engine, tokenizer, ex, 3, tokens) if reused is None else old["outputs"][reused]
            record = dict(question=q, image=e["image_id"], prefix_map=prefix, complete_map=complete,
                          reused_index=reused, output=output)
            tmp = folder / f"{q}.tmp"
            tmp.write_text(json.dumps(record) + "\n")
            tmp.replace(folder / f"{q}.json")
            print(f"Completed {q}", flush=True)


def report(directory):
    entries, previous_scores = cohort()
    assert {p.stem for p in (directory/"records").glob("*.json")} == {str(e["question_id"]) for e in entries}
    preds = {k: {} for k in ("B", "D", "C")}
    rows = []
    truncated = 0
    for e in entries:
        q = e["question_id"]
        old = old_record(e)
        r = json.loads((directory/"records"/f"{q}.json").read_text())
        assert (r["question"], r["image"]) == (q, e["image_id"])
        assert np.max(np.abs(np.subtract(r["complete_map"], old["maps"]["C"]))) < 1e-6
        arms = {k:old["outputs"][old["arms"][k]] for k in ("B","C")}
        arms["D"] = r["output"]
        assert top(r["complete_map"]) == arms["C"]["tokens"]
        assert top(r["prefix_map"]) == arms["D"]["tokens"]
        i = lookup(old, arms["D"]["tokens"])
        assert r["reused_index"] == i
        if i is not None:
            assert r["output"] == old["outputs"][i]
        ids = arms["D"]["ids"]
        assert 1 <= len(ids) <= 128 and (ids[-1] == 2 or len(ids) == 128)
        truncated += int(ids[-1] != 2)
        for k in preds:
            preds[k][q] = arms[k]["text"]
        rows.append(dict(question=q,image=e["image_id"],digit=e["target_answer"], reused=i is not None,
                         DB_patch_change=arms["D"]["tokens"] != arms["B"]["tokens"],
                         CD_patch_change=arms["C"]["tokens"] != arms["D"]["tokens"]))
    for key, predictions in preds.items():
        values = score(entries, predictions)
        for r in rows:
            q = r["question"]
            r[key] = values[q]
            if key in ("B","C"):
                assert values[q] == float(previous_scores[q][key])
    s = {k:np.array([r[k] for r in rows]) for k in preds}
    draws = np.random.default_rng(2026112601).integers(len(rows),size=(10000,len(rows)))
    sys.path.insert(0, str(HERE.parents[1] / "criterion_budget"))
    from analyze import paired
    contrasts = {a+b:paired(s[a]-s[b], draws) for a,b in [("D","B"),("C","D"),("C","B")]}
    assert np.allclose((s["D"]-s["B"])+(s["C"]-s["D"]), s["C"]-s["B"])
    result = dict(n=len(rows), parent_job=643284, job=directory.name, means_pct={k:100*v.mean() for k,v in s.items()},
                  contrasts=contrasts, reused=sum(r["reused"] for r in rows), truncated_D=truncated,
                  changed_sets={k:sum(r[k+"_patch_change"] for r in rows) for k in ("DB","CD")})
    (directory/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    with (directory/"per_image.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("measure","report"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.stage == "measure":
        measure(args.directory)
    else:
        report(args.directory)
