"""Fixed selection and reference rules for the budget transfer study."""
from pathlib import Path
import json
import random
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'window_groups'))
from protocol import window_tokens

LAYERS = (0, 3)
BUDGETS = (4, 72, 144)
SEED = 2026112201
FULL = tuple(range(576))
WINDOWS = [tuple(window_tokens(i)) for i in range(144)]
ORDER = {'uniform': 0, 'diverse': 1, 'question_top': 2}


def read(path):
    return json.loads(Path(path).read_text())


def simple_paths(entry):
    canonical = entry['target_answer']
    forms = {canonical, canonical[:1].upper() + canonical[1:]}
    return [v['token_ids'] for v in entry['answer_variants'] if forms.intersection(v['aliases'])]


def ranking(scores):
    expanded = np.empty(576, dtype=np.float64)
    for window, score in zip(WINDOWS, scores, strict=True):
        expanded[list(window)] = score
    assert np.isfinite(expanded).all()
    return np.argsort(-expanded).tolist()


def choices(entry, maps, anchor_maps, layer):
    ranked = {k: ranking(maps[k][:144]) for k in ('first', 'simple')}
    result = {}
    for budget in BUDGETS:
        for key, order in ranked.items():
            result[f'{budget}/{key}'] = tuple(sorted(order[:budget]))
    for seed in range(3):
        order = random.Random(f'{SEED}:{entry["question_id"]}:{seed}').sample(range(144), 144)
        for budget in BUDGETS:
            result[f'{budget}/random{seed}'] = tuple(sorted(t for w in order[:budget//4] for t in WINDOWS[w]))
    if layer == 0:
        groups = sorted(entry['groups'], key=lambda g: (ORDER[g['kind']], g['repeat']))
        for key in ('first','simple'):
            result['anchor/'+key] = tuple(groups[int(np.argmax(anchor_maps[key]))]['tokens'])
    result['empty'] = ()
    result['full'] = FULL
    return result
