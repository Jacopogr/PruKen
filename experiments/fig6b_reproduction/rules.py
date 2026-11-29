"""Fixed rules for the Fig. 6b reproduction: targets, criteria paths, rankings and arms."""
from collections import Counter
from pathlib import Path
import json
import random
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'criterion_budget'))
from design import FULL, WINDOWS, ranking  # noqa: E402  criterion_budget: 576 expansion + upstream argsort

LAYERS = (0, 1, 3, 10, 16, 20)          # x-axis of paper Fig. 6b
BUDGETS = (72, 144)                      # 88% and 75% pruned
CRITERIA = ('A', 'C', 'S')               # paper first token, two-casing+EOS teacher-forced, free-running sequence
SAMPLE_SEED = 2026112801
RANDOM_SEED = 2026112802
BOOTSTRAP_SEED = 2026112803
COUNT = 1000
EOS = 2

# Values read from the paper's Fig. 6b (LLaVA-1.5-7B, TextVQA val, first-token information).
PAPER = dict(original=58.3,
             A={72: dict(zip(LAYERS, (57.6, 61.4, 61.7, 61.9, 61.2, 60.9))),
                144: dict(zip(LAYERS, (59.1, 61.3, 61.5, 61.5, 61.3, 60.9)))},
             # Fig. 14 left, "seq-token" bars at K3 and K10.
             S={72: {3: 60.4, 10: 60.7}, 144: {3: 60.4, 10: 61.0}})


def read(path):
    return json.loads(Path(path).read_text())


def best_answer(raw_answers, normalize):
    """Upstream textvqa_best_answer: highest soft-score unique normalized answer.

    Soft score is monotone in the count, so the maximum is the most frequent
    normalized answer. Upstream breaks ties by set iteration order (hash dependent);
    here ties are broken lexicographically. An empty winner falls back to the most
    common raw answer, as upstream does.
    """
    counts = Counter(normalize(a) for a in raw_answers)
    best = min(counts, key=lambda s: (-counts[s], s))
    fallback = not best
    if fallback:
        best = Counter(raw_answers).most_common(1)[0][0].strip()
    return best, fallback


def criterion_paths(answer, encode):
    """Our criterion C: canonical and initial-capital forms, each terminated by EOS, deduplicated."""
    forms = [answer, answer[:1].upper() + answer[1:]]
    paths = []
    for text in forms:
        ids = encode(text) + [EOS]
        if ids not in paths:
            paths.append(ids)
    return paths


def random_order(question_id):
    return random.Random(f'{RANDOM_SEED}:{question_id}').sample(range(144), 144)


def selections(question_id, maps):
    """Kept patch sets per arm for one layer. maps[c] holds 144 window scores."""
    result = {}
    for c in CRITERIA:
        order = ranking(maps[c][:144])
        for b in BUDGETS:
            result[f'{c}/{b}'] = tuple(sorted(order[:b]))
    order = random_order(question_id)
    for b in BUDGETS:
        result[f'random/{b}'] = tuple(sorted(t for w in order[:b // 4] for t in WINDOWS[w]))
    return result


def free_running_score(probs, eos_at):
    """Mean reference-token probability over steps up to and including the first EOS step."""
    probs = np.asarray(probs, dtype=np.float64)
    stop = len(probs) if eos_at is None else eos_at + 1
    return float(probs[:stop].mean())
