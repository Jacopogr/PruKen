"""Replay four OCR controls, then measure both rankings without the OCR line."""
import argparse
import json
from pathlib import Path
import sys

from cohort import ARMS, HERE, load_pairs, split_prompt

sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from run import Engine, generate, maps_for_sets, wm
from design import ROOT, WINDOWS, ranking, simple_paths
import torch


@torch.inference_mode()
def measure(directory):
    entries, historical = load_pairs()
    tokenizer, model, processor, _ = wm.load()
    from llava.conversation import conv_templates
    from llava.eval.m4c_evaluator import TextVQAAccuracyEvaluator

    engine = Engine(model)
    scorer = TextVQAAccuracyEvaluator()
    for condition, cohort in [("ocr_control", entries[:4]), ("without_ocr", entries)]:
        folder = directory / condition
        folder.mkdir(parents=True, exist_ok=True)
        for i, entry in enumerate(cohort, 1):
            question = entry["question_id"]
            prompt = entry["prompt"] if condition == "ocr_control" else split_prompt(entry)[0]
            conv = conv_templates["vicuna_v1"].copy()
            conv.append_message(conv.roles[0], "<image>\n" + prompt)
            conv.append_message(conv.roles[1], None)
            example = dict(entry, prompt=prompt, rendered_prompt=conv.get_prompt(),
                           reference_ids=entry["reference_token_ids"])
            ex = wm.prepare_example(tokenizer, model, processor, example, (ROOT / entry["image_path"]).parent)
            paths = simple_paths(entry)
            size = max(1, min(48, 12000 // (ex.n - 576 + max(map(len, paths)) + 4)))
            maps = maps_for_sets(model, ex, 3, paths, WINDOWS, size, include_first_case=True)
            arms, outputs = {}, {}
            for key in ARMS.values():
                tokens = tuple(sorted(ranking(maps[key])[:72]))
                if tokens not in outputs:
                    output = generate(engine, tokenizer, ex, 3, tokens)
                    output["score"] = scorer.eval_pred_list([dict(pred_answer=output["text"], gt_answers=entry["reference_answers"])])
                    output["tokens"] = list(tokens)
                    outputs[tokens] = output
                arms[key] = outputs[tokens]
                if condition == "ocr_control":
                    assert arms[key] == historical[question]["arms"][key], (question, key)
            record = dict(question=question, image=entry["image_id"], prompt=prompt, condition=condition,
                          maps={k: maps[k] for k in ARMS.values()}, arms=arms)
            dest = folder / f"{question}.json"
            tmp = dest.with_suffix(".tmp")
            tmp.write_text(json.dumps(record) + "\n")
            tmp.replace(dest)
            print(f"{condition} {i}/{len(cohort)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    measure(parser.parse_args().directory)
