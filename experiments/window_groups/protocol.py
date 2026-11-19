"""Window geometry, group construction, readouts and interaction statistics.

Pure Python + numpy (no torch): shared by the GPU runner and the CPU analysis,
and testable on any machine.

Unit: the paper's 2x2 window. LLaVA-1.5 encodes the image as a 24x24 patch grid,
so there are 12x12 = 144 windows. Window w = 12*r + c covers patch rows 2r, 2r+1
and columns 2c, 2c+1, i.e. upstream `get_token_list(2, x=c+1, y=r+1)`.
"""
import math
import random

import numpy as np

GRID, WGRID, NWIN = 24, 12, 144
OFFSET, PATCHES = 35, 576
SPACE_PIECE, EOS = 29871, 2
LAYERS = [0, 1, 2, 4, 8]
SIZES = [2, 4, 8]
CONTEXT_SIZE = 4
RANDOM_DRAWS = 5
SEED = 2026111901
CRITERIA = ['spatial', 'similar', 'diverse', 'pertinence']
START_LABELS = ['high', 'median', 'low']
MAX_PADDING = 0.5
# Start window + largest group + a margin, so that every order has enough companions.
MIN_CANDIDATES = 1 + max(SIZES) + 3


def window_tokens(w):
    """Patch indices (0..575) of window w, in upstream get_token_list order."""
    r, c = divmod(w, WGRID)
    s = 2*r*GRID + 2*c
    return [s, s+1, s+GRID, s+GRID+1]


def upstream_xy(w):
    """(x, y) arguments of upstream get_token_list(2, x, y) for window w."""
    r, c = divmod(w, WGRID)
    return c+1, r+1


def tokens_of(windows):
    windows = list(windows)
    assert len(set(windows)) == len(windows), 'repeated window'
    assert all(0 <= w < NWIN for w in windows)
    return sorted(t for w in windows for t in window_tokens(w))


def padding_fraction(w, width, height):
    """Fraction of window w in LLaVA's square padding (image_aspect_ratio='pad').

    expand2square centres the image on a max(width, height) square, later resized
    to 336x336, so the padding is a band on two opposite sides.
    """
    side = max(width, height)
    x0 = (side-width)//2/side; x1 = x0+width/side
    y0 = (side-height)//2/side; y1 = y0+height/side
    r, c = divmod(w, WGRID)
    def overlap(a0, a1, b0, b1):
        return max(0., min(a1, b1)-max(a0, b0))
    inside = overlap(c/WGRID, (c+1)/WGRID, x0, x1)*overlap(r/WGRID, (r+1)/WGRID, y0, y1)
    return min(1., max(0., round(1.-inside*WGRID*WGRID, 9)))


def eligible_windows(width, height, max_padding=MAX_PADDING):
    return [w for w in range(NWIN) if padding_fraction(w, width, height) <= max_padding+1e-9]


def rank_windows(gains, candidates):
    """Candidates by decreasing single-window gain (paper metric); ties by index."""
    return sorted(candidates, key=lambda w: (-gains[w], w))


def start_positions(n):
    """Rank positions of the three starts among n ranked candidates.

    The low start is the 90th percentile, not the last window: at the bottom many
    windows are indistinguishable from the void and the very last may be a
    distractor (negative gain), a different phenomenon.
    """
    return {'high': 0, 'median': round(.5*(n-1)), 'low': round(.9*(n-1))}


def _distance(a, b):
    (ra, ca), (rb, cb) = divmod(a, WGRID), divmod(b, WGRID)
    return math.hypot(ra-rb, ca-cb)


def companion_order(criterion, start, candidates, *, cosine=None, attention=None, rng=None):
    """Order in which `criterion` adds companions to `start` (start excluded)."""
    pool = [w for w in candidates if w != start]
    if criterion == 'spatial':
        return sorted(pool, key=lambda w: (_distance(w, start), w))
    if criterion == 'similar':
        return sorted(pool, key=lambda w: (-float(cosine[start, w]), w))
    if criterion == 'diverse':
        chosen, order, left = [start], [], list(pool)
        nearest = {w: float(cosine[w, start]) for w in left}  # max cosine to the chosen set
        while left:
            best = min(left, key=lambda w: (nearest[w], w))
            order.append(best); left.remove(best); chosen.append(best)
            for w in left:
                nearest[w] = max(nearest[w], float(cosine[w, best]))
        return order
    if criterion == 'pertinence':
        return sorted(pool, key=lambda w: (-float(attention[w]), w))
    if criterion == 'random':
        pool = sorted(pool); rng.shuffle(pool)
        return pool
    raise ValueError(criterion)


def build_groups(question_id, layer, comparison, ranked, cosine, attention, excluded=()):
    """All nested groups of one comparison for one example and layer.

    `ranked` are the eligible windows by decreasing single gain. Every criterion
    starts from the same start window; the group of size n is the start plus the
    first n-1 companions, so smaller groups are prefixes of larger ones.
    """
    excluded = set(excluded)
    candidates = [w for w in ranked if w not in excluded]
    if len(candidates) < MIN_CANDIDATES:
        return []
    groups = []
    for label, position in start_positions(len(candidates)).items():
        start = candidates[position]
        orders = [(c, None, companion_order(c, start, candidates, cosine=cosine, attention=attention))
                  for c in CRITERIA]
        for draw in range(RANDOM_DRAWS):
            rng = random.Random(f'{SEED}:{question_id}:{layer}:{comparison}:{label}:{draw}')
            orders.append(('random', draw, companion_order('random', start, candidates, rng=rng)))
        for criterion, draw, order in orders:
            for size in SIZES:
                groups.append(dict(comparison=comparison, start_label=label, start_rank=position,
                                   start_window=start, criterion=criterion, draw=draw, size=size,
                                   windows=sorted([start]+order[:size-1])))
    return groups


def context_windows(ranked):
    """Secondary-comparison context: the top eligible windows by the paper metric."""
    return sorted(ranked[:CONTEXT_SIZE])


def content_index(reference_ids):
    """First answer position that is not the bare SentencePiece piece."""
    return next((i for i, t in enumerate(reference_ids) if t != SPACE_PIECE), None)


def readouts(token_logprobs, reference_ids, argmax_ok):
    """Scalar readouts of one condition from teacher-forced log-probs.

    `token_logprobs` has T+1 entries: the T reference tokens, then EOS.
    """
    T = len(reference_ids)
    assert T > 0 and len(token_logprobs) == len(argmax_ok) == T+1
    i = content_index(reference_ids)
    return dict(p_first=math.exp(token_logprobs[0]), lp_first=token_logprobs[0],
                lp_content=token_logprobs[i] if i is not None else None,
                lp_seq=sum(token_logprobs[:T]), lp_seq_eos=sum(token_logprobs),
                tf_match=bool(all(argmax_ok)))


READOUTS = ['p_first', 'lp_first', 'lp_content', 'lp_seq', 'lp_seq_eos', 'tf_match']


def interaction(value, base, windows):
    """Gain of a group over `base`, its singles, and the excess over additivity.

    `value(frozenset_of_windows)` returns the readout with those windows kept.
    Singles are measured as base + one window.
    """
    base = frozenset(base)
    v0 = value(base)
    singles = [value(base | {w})-v0 for w in windows]
    joint = value(base | frozenset(windows))-v0
    return dict(joint_gain=joint, sum_singles=sum(singles), best_single=max(singles),
                excess=joint-sum(singles))
