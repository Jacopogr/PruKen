"""Frozen candidate construction and enumeration of retained visual sets."""
from itertools import combinations
import random

SOURCE_SHA256 = "ac7aae5efccc44adfca9b94ca109df29ec0fd63ba9950deeae375b6b168bc27c"
BUDGETS = (72, 144)
LAYERS = (0, 20)
GROUP_SEED = 2026111801
BOOTSTRAP_SEED = 2026111802


def deletion_subsets(group):
    return [subset for size in range(5) for subset in combinations(group, size)]


def retained_after(context, removed):
    return tuple(sorted(set(context).difference(removed)))


def candidate_design(question_id, divprune_order):
    assert len(divprune_order) == len(set(divprune_order)) == 144
    assert all(0 <= token < 576 for token in divprune_order)
    candidates = random.Random(f"{GROUP_SEED}:{question_id}").sample(divprune_order[:72], 24)
    groups = [sorted(candidates[i:i + 4]) for i in range(0, 24, 4)]
    retained = [(), tuple(range(576))]
    retained.extend((token,) for token in sorted(candidates))
    for budget in BUDGETS:
        context = divprune_order[:budget]
        for group in groups:
            retained.extend(retained_after(context, subset) for subset in deletion_subsets(group))
    return groups, list(dict.fromkeys(retained))
