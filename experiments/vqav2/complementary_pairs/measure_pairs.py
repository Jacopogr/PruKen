"""Decode every image in the frozen pilot under the six depth interventions."""
import argparse
import json
from pathlib import Path
import sys

from analyze_pairs import ARMS, HERE, sha
from prepare import BASE
sys.path.insert(0, str(HERE.parents[1] / "criterion_budget"))
from run import Engine, FULL, generate, wm
import torch


@torch.inference_mode()
def measure(directory, manifest=HERE / "input.json", arms_plan=ARMS):
    digest = sha(manifest)
    tokenizer, model, processor, _ = wm.load()
    from llava.conversation import conv_templates
    engine = Engine(model)
    dest = directory / "records"
    dest.mkdir(parents=True, exist_ok=True)
    pairs = json.loads(manifest.read_text())["pairs"]
    for i, pair in enumerate(pairs, 1):
        zero_ids = []
        for e in pair:
            conv = conv_templates["vicuna_v1"].copy()
            conv.append_message(conv.roles[0], "<image>\n" + e["prompt"])
            conv.append_message(conv.roles[1], None)
            # prepare_example also constructs a teacher sequence. Only its unextended prompt enters generate.
            entry = dict(e, rendered_prompt=conv.get_prompt(), reference_ids=[tokenizer.eos_token_id])
            ex = wm.prepare_example(tokenizer, model, processor, entry, BASE / "images")
            arms = {}
            for name, layer in arms_plan.items():
                out = generate(engine, tokenizer, ex, 0 if layer is None else layer, FULL if layer is None else ())
                arms[name] = dict(text=out["text"], ids=out["ids"], ended_eos=out["ids"][-1] == tokenizer.eos_token_id)
            if "K0" in arms:
                zero_ids.append(arms["K0"]["ids"])
            record = dict(question=e["question_id"], image=e["image_id"], manifest=digest, arms=arms)
            path = dest / f"{e['question_id']}.json"
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(record) + "\n")
            tmp.replace(path)
        assert not zero_ids or zero_ids[0] == zero_ids[1], i
        print(f"pairs {i}/{len(pairs)}", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    measure(cli.parse_args().directory)
