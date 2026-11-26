"""Measure the two label-informed selectors and fixed reference arms on VQAv2."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from run import Engine, generate, maps_for_sets, wm
from design import WINDOWS
sys.path.insert(0, str(HERE))
from report import load_manifest, summarize
from metrics import BASE, choices, plan_size, scoring_check
import torch


@torch.inference_mode()
def run_study(directory):
    scoring_check()
    data, digest = load_manifest()
    tokenizer, model, processor, _ = wm.load()
    from llava.conversation import conv_templates
    engine = Engine(model)
    entries = data["pilot"]
    for stage in ("pilot", "main"):
        dest = directory / stage / "records"
        dest.mkdir(parents=True, exist_ok=True)
        for i, e in enumerate(entries, 1):
            q = e["question_id"]
            conv = conv_templates["vicuna_v1"].copy()
            conv.append_message(conv.roles[0], "<image>\n" + e["prompt"])
            conv.append_message(conv.roles[1], None)
            ex = wm.prepare_example(tokenizer, model, processor, dict(e, rendered_prompt=conv.get_prompt()), BASE / "images")
            paths = e["paths"]
            assert tokenizer.encode(e["target_answer"], add_special_tokens=False) == e["reference_ids"]
            assert all(p[-1] == tokenizer.eos_token_id for p in paths)
            size = max(1, min(48, 12000 // (ex.n - 576 + max(map(len, paths)) + 4)))
            values = maps_for_sets(model, ex, 3, paths, WINDOWS, size, include_first_case=True)
            maps = dict(B=values["first_case"], C=values["simple"])
            errors = []
            if stage == "pilot" and i <= 4:
                initials = sorted({p[0] for p in paths})
                for w in (0, 143):
                    logits = engine.forward(ex.embeds, ex.positions[:, :ex.n], 3, WINDOWS[w])
                    error = abs(maps["B"][w] - logits[0,0].softmax(-1)[initials].double().sum().item())
                    assert error <= .005, (q, w, error)
                    errors.append(error)
            selections = choices(q, maps)
            outputs, index = [], {}
            for tokens in dict.fromkeys(selections.values()):
                index[tokens] = len(outputs)
                outputs.append(generate(engine, tokenizer, ex, 3, tokens))
            record = dict(question=q, image=e["image_id"], manifest=digest, maps=maps,
                          arms={k:index[v] for k,v in selections.items()}, outputs=outputs, check_errors=errors)
            path = dest / f"{q}.json"
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(record) + "\n")
            tmp.replace(path)
            print(f"{stage} {i}/{len(entries)}", flush=True)
        delta = summarize(dest.parent, entries, digest)
        if stage == "pilot":
            plan = plan_size(delta)
            (directory / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
            print(f"Locked main N = {plan['main_n']}", flush=True)
            entries = data["main_pool"][:plan["main_n"]]


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    run_study(cli.parse_args().directory)
