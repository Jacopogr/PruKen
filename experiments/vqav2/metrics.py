"""Official VQA evaluation with the upstream LLaVA submission preprocessing."""
import copy
import hashlib
import math
from pathlib import Path
import random
import sys
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "artifacts/vqav2"
sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from design import FULL, SEED, WINDOWS, ranking
sys.path.insert(0, str(ROOT / "third_party/information-horizon/llava/eval"))
from m4c_evaluator import EvalAIAnswerProcessor

KEYS = ("B", "C", "random0", "random1", "random2", "full")


def official_class():
    path = BASE / "sources/vqaEval.py"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "f08edfcad5be0112500993e245c706b6cb928eadebe203f89f838e5e0d04bec8"
    source = path.read_text().expandtabs(8)
    for msg in ("computing accuracy", "Done computing accuracy"):
        source = source.replace(f'print "{msg}"', f'print("{msg}")')
    ns = {}
    exec(compile(source, str(path), "exec"), ns)
    return ns["VQAEval"]


def score(entries, predictions):
    labels = {e["question_id"]: copy.deepcopy(e["annotation"]) for e in entries}
    normalize = EvalAIAnswerProcessor()
    assert labels.keys() == predictions.keys()
    outputs = {q: {"answer": normalize(p)} for q, p in predictions.items()}
    evaluator = official_class()(SimpleNamespace(qa=labels, getQuesIds=lambda: list(labels)),
                                 SimpleNamespace(qa=outputs))
    evaluator.evaluate()
    return {q: v / 100 for q, v in evaluator.evalQA.items()}


def plan_size(delta):
    sd = float(np.std(delta, ddof=1))
    return dict(pilot_n=len(delta), sd=sd, main_n=min(600, max(400, math.ceil((1.96 * sd / .02)**2))))


def choices(q, maps):
    selected = {key: tuple(sorted(ranking(maps[key])[:72])) for key in ("B", "C")}
    for seed in range(3):
        rng = random.Random(f"{SEED}:{q}:{seed}")
        windows = rng.sample(range(144), 144)[:18]
        selected[f"random{seed}"] = tuple(sorted(t for w in windows for t in WINDOWS[w]))
    selected["full"] = FULL
    return selected


def scoring_check():
    def entry(q, answers):
        return dict(question_id=q, annotation=dict(question_id=q, question_type="test", answer_type="other",
                    answers=[{"answer_id": i+1, "answer": v} for i, v in enumerate(answers)]))
    entries = [entry(1, ["yes"]*10), entry(2, ["2"]*2 + ["3"]*8), entry(3, ["red"]*10)]
    assert score(entries, {1: "Yes.", 2: "two", 3: "green"}) == {1: 1., 2: .6, 3: 0.}
