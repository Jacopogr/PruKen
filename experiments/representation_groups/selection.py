"""Outcome-blind quartet selection from a fixed cosine matrix."""
from itertools import combinations
import random

import numpy as np

SEED = 2026111601
KINDS = ['uniform', 'local_2x2', 'similar', 'diverse']


def select_groups(cosine, question_id):
    cosine = np.asarray(cosine)
    assert cosine.shape == (576, 576) and np.isfinite(cosine).all()
    rng = random.Random(f'{SEED}:{question_id}')
    anchors = rng.sample(range(576), 2)
    groups = []
    for repeat, anchor in enumerate(anchors):
        uniform = sorted(rng.sample(range(576), 4))
        row, col = min(anchor // 24, 22), min(anchor % 24, 22)
        local = [24 * row + col, 24 * row + col + 1,
                 24 * (row + 1) + col, 24 * (row + 1) + col + 1]
        nearest = [i for i in np.argsort(-cosine[anchor], kind='stable') if i != anchor][:3]
        diverse = [anchor]
        while len(diverse) < 4:
            # Maximise minimum cosine distance to members already selected.
            maximum_similarity = cosine[:, diverse].max(axis=1).copy()
            maximum_similarity[diverse] = np.inf
            diverse.append(int(np.argmin(maximum_similarity)))
        for kind, tokens in zip(KINDS, [uniform, local, [anchor] + nearest, diverse]):
            tokens = sorted(int(i) for i in tokens)
            pairs = list(combinations(tokens, 2))
            groups.append(dict(kind=kind, repeat=repeat, tokens=tokens,
                anchor=None if kind == 'uniform' else anchor,
                mean_pair_cosine=float(np.mean([cosine[i, j] for i, j in pairs])),
                mean_manhattan_distance=float(np.mean([
                    abs(i // 24 - j // 24) + abs(i % 24 - j % 24) for i, j in pairs]))))
    return groups
