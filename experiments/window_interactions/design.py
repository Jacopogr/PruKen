"""Spatial interventions on the 12 by 12 grid of disjoint 2 by 2 windows."""
import random

LAYERS = (0, 1, 2, 4, 8, 16, 20)
CONTEXT_LAYERS = (0, 4, 8)
SEED = 2026111901
FULL = tuple(range(576))


def patches(windows):
    tokens = []
    for window in windows:
        row, col = divmod(window, 12)
        if not 0 <= window < 144:
            raise ValueError(window)
        start = 48 * row + 2 * col
        tokens.extend((start, start + 1, start + 24, start + 25))
    if len(tokens) != len(set(tokens)):
        raise ValueError("Overlapping windows")
    return tuple(sorted(tokens))


def neighbors(window):
    row, col = divmod(window, 12)
    return [12 * r + c for r, c in ((row-1, col), (row+1, col), (row, col-1), (row, col+1))
            if 0 <= r < 12 and 0 <= c < 12]


def candidates(qid):
    rng = random.Random(f"{SEED}:{qid}")
    orders = [rng.sample(range(144), 8) for _ in range(2)]
    adjacent = [rng.choice(neighbors(order[0])) for order in orders]
    used = set(orders[0] + orders[1] + adjacent)
    context = rng.sample(sorted(set(range(144)) - used), 4)
    return dict(orders=orders, adjacent=adjacent, context=context)


def contrasts(design, layer):
    for repeat, order in enumerate(design['orders']):
        for size in (2, 4, 8):
            yield 'uniform', repeat, (), order[:size]
        yield 'adjacent', repeat, (), [order[0], design['adjacent'][repeat]]
        if layer in CONTEXT_LAYERS:
            yield 'context', repeat, design['context'], order[:2]


def retained(design, layer, precision=False):
    sets = {(), FULL}
    for kind, repeat, context, group in contrasts(design, layer):
        if precision and (kind != 'uniform' or len(group) != 2):
            continue
        sets.add(patches(context))
        sets.update(patches([*context, w]) for w in group)
        sets.add(patches([*context, *group]))
    return sorted(sets, key=lambda s: (len(s), s))
