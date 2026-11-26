"""Replay historical K3 outputs and measure layer-specific interventions."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from run import Engine, generate, maps_for_sets, wm
from transformers.cache_utils import DynamicCache
from design import FULL, ROOT, WINDOWS, read, simple_paths
from conditions import DEPTHS, selections
sys.path.insert(0, str(HERE.parent / "criterion_ocr"))
from cohort import load_pairs
import torch


def native_check(engine, ex, tokens):
    positions = ex.positions[:, :ex.n]
    direct = engine.forward(ex.embeds, positions, 24, tokens, cache=DynamicCache())
    with engine.intervention(positions, 24, tokens):
        native = engine.model(inputs_embeds=ex.embeds, position_ids=positions, use_cache=False).logits[:, -1:]
    error = (native.float().softmax(-1) - direct.softmax(-1)).abs().max().item()
    assert error <= .005, error
    return error


@torch.inference_mode()
def measure(directory):
    manifest = HERE / "input.json"
    new = read(manifest)
    fingerprint = hashlib.sha256(manifest.read_bytes()).hexdigest()
    prior, history = load_pairs()
    old_images = {e["image_id"] for e in prior} | set(read(HERE.parent / "first_token_case/input.json")["excluded"])
    images = {e["image_id"] for e in new["examples"]}
    assert len(images) == len(new["examples"]) == 400 and images.isdisjoint(old_images)
    tokenizer, model, processor, _ = wm.load()
    from llava.conversation import conv_templates
    from llava.eval.m4c_evaluator import TextVQAAccuracyEvaluator
    engine, scorer = Engine(model), TextVQAAccuracyEvaluator()
    for stage, entries in [("checks", prior[:24]), ("main", new["examples"])]:
        dest = directory / stage
        dest.mkdir(parents=True, exist_ok=True)
        for i, e in enumerate(entries, 1):
            q = e["question_id"]
            start = time.monotonic()
            conv = conv_templates["vicuna_v1"].copy()
            conv.append_message(conv.roles[0], "<image>\n" + e["prompt"])
            conv.append_message(conv.roles[1], None)
            entry = dict(e, reference_ids=e["reference_token_ids"], rendered_prompt=conv.get_prompt())
            ex = wm.prepare_example(tokenizer, model, processor, entry, (ROOT / e["image_path"]).parent)
            paths = simple_paths(e)
            assert paths and all(len(p) > 1 and p[-1] == tokenizer.eos_token_id for p in paths)
            size = max(1, min(48, 12000 // (ex.n - 576 + max(map(len, paths)) + 4)))
            def decode(layer, tokens):
                arm = generate(engine, tokenizer, ex, layer, tokens)
                arm["tokens"] = list(tokens)
                arm["score"] = scorer.eval_pred_list([dict(pred_answer=arm["text"], gt_answers=e["reference_answers"])])
                return arm
            full = decode(3, FULL)
            row = dict(question=q, image=e["image_id"], full=full, layers={}, main_manifest_sha256=fingerprint)
            for layer in ((3,) if stage == "checks" else DEPTHS):
                values = maps_for_sets(model, ex, layer, paths, WINDOWS, size, include_first_case=True)
                maps = dict(B=values["first_case"], C=values["simple"])
                selected = selections(q, maps)
                arms = {}
                outputs = {}
                for key, tokens in selected.items():
                    if stage == "checks" and key not in ("B", "C"):
                        continue
                    if tokens not in outputs:
                        outputs[tokens] = decode(layer, tokens)
                    arms[key] = outputs[tokens]
                row["layers"][layer] = dict(maps=maps, arms=arms)
            if stage == "checks":
                for arm, key in [("B", "first_case"), ("C", "simple")]:
                    assert arms[arm] == history[q]["arms"][key], (q, arm)
                assert decode(24, FULL) == full, q
                row["k24_errors"] = [native_check(engine, ex, selected["B"]), native_check(engine, ex, ())]
            row["seconds"] = time.monotonic() - start
            path = dest / f"{q}.json"
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(row) + "\n")
            tmp.replace(path)
            print(f"{stage} {i}/{len(entries)} ({row['seconds']:.1f}s)", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    measure(cli.parse_args().directory)
