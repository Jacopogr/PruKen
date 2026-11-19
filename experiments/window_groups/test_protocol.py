import math
import random

import numpy as np
import pytest

import protocol as P


def upstream_get_token_list(size, x, y):
    # Copy of third_party/information-horizon/.../modeling_llama_self.py:102-112
    if size == 0 or x == 0 or y == 0:
        return []
    return [(x-1)*size + (y-1)*size*24 + i*24 + j for i in range(size) for j in range(size)]


def test_window_matches_upstream():
    for w in range(P.NWIN):
        assert P.window_tokens(w) == upstream_get_token_list(2, *P.upstream_xy(w))
    assert P.window_tokens(0) == [0, 1, 24, 25]
    assert P.window_tokens(143) == [550, 551, 574, 575]
    assert sorted(t for w in range(P.NWIN) for t in P.window_tokens(w)) == list(range(576))
    assert P.tokens_of([1, 0]) == [0, 1, 2, 3, 24, 25, 26, 27]
    with pytest.raises(AssertionError):
        P.tokens_of([0, 0])


def test_padding():
    assert all(P.padding_fraction(w, 300, 300) == 0 for w in range(P.NWIN))
    for c in range(12):
        for r in (0, 1, 2, 9, 10, 11):
            assert P.padding_fraction(12*r+c, 200, 100) == pytest.approx(1.0)
        for r in range(3, 9):
            assert P.padding_fraction(12*r+c, 200, 100) == pytest.approx(0.0)
    assert len(P.eligible_windows(200, 100)) == 72
    # Tall image: padding on columns instead of rows.
    assert P.padding_fraction(0, 100, 200) == pytest.approx(1.0)
    assert P.padding_fraction(5, 100, 200) == pytest.approx(0.0)


def test_rank_and_starts():
    gains = {w: 0.0 for w in range(P.NWIN)}
    gains[7] = 0.5; gains[3] = 0.5; gains[100] = 0.9
    assert P.rank_windows(gains, range(P.NWIN))[:3] == [100, 3, 7]
    assert P.start_positions(144) == {'high': 0, 'median': 72, 'low': 129}
    assert P.start_positions(140) == {'high': 0, 'median': 70, 'low': 125}


def toy_cosine():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(P.NWIN, 8))
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    return x @ x.T


def test_orders():
    candidates = list(range(P.NWIN))
    assert P.companion_order('spatial', 0, candidates)[:3] == [1, 12, 13]
    cos = toy_cosine()
    similar = P.companion_order('similar', 5, candidates, cosine=cos)
    assert 5 not in similar and len(similar) == P.NWIN - 1
    assert all(cos[5, a] >= cos[5, b] for a, b in zip(similar, similar[1:]))
    diverse = P.companion_order('diverse', 5, candidates, cosine=cos)
    chosen = [5]
    for w in diverse[:5]:
        rest = [c for c in candidates if c not in chosen]
        best = min(rest, key=lambda c: (max(cos[c, j] for j in chosen), c))
        assert w == best
        chosen.append(w)
    att = np.arange(P.NWIN, dtype=float)
    assert P.companion_order('pertinence', 143, candidates, attention=att)[:3] == [142, 141, 140]
    r1 = P.companion_order('random', 5, candidates, rng=random.Random('a'))
    r2 = P.companion_order('random', 5, candidates, rng=random.Random('a'))
    r3 = P.companion_order('random', 5, candidates, rng=random.Random('b'))
    assert r1 == r2 != r3 and sorted(r1) == [c for c in candidates if c != 5]


def test_groups_nested_and_excluded():
    cos = toy_cosine(); att = np.linspace(0, 1, P.NWIN)
    ranked = list(range(P.NWIN))
    excluded = ranked[:P.CONTEXT_SIZE]
    groups = P.build_groups(42, 1, 'context', ranked, cos, att, excluded=excluded)
    assert len(groups) == 3 * (len(P.CRITERIA) + P.RANDOM_DRAWS) * len(P.SIZES)
    by_order = {}
    for g in groups:
        assert g['start_window'] in g['windows'] and len(g['windows']) == g['size']
        assert not set(g['windows']) & set(excluded)
        assert g['windows'] == sorted(g['windows'])
        by_order.setdefault((g['start_label'], g['criterion'], g['draw']), []).append(g)
    for gs in by_order.values():
        gs.sort(key=lambda g: g['size'])
        for small, large in zip(gs, gs[1:]):
            assert set(small['windows']) < set(large['windows'])
    starts = {g['start_label']: g['start_window'] for g in groups}
    candidates = ranked[P.CONTEXT_SIZE:]
    assert starts == {'high': candidates[0], 'median': candidates[70], 'low': candidates[125]}
    again = P.build_groups(42, 1, 'context', ranked, cos, att, excluded=excluded)
    assert again == groups


def test_small_pool_skipped():
    cos = toy_cosine(); att = np.zeros(P.NWIN)
    assert P.build_groups(1, 0, 'primary', list(range(10)), cos, att) == []


def test_readouts_space_piece():
    r = P.readouts([-0.1, -2.0, -0.5], [29871, 500], [True, True, True])
    assert r['lp_first'] == -0.1 and r['lp_content'] == -2.0
    assert r['lp_seq'] == pytest.approx(-2.1) and r['lp_seq_eos'] == pytest.approx(-2.6)
    assert r['p_first'] == pytest.approx(math.exp(-0.1)) and r['tf_match'] is True
    r = P.readouts([-0.3, -0.2], [700], [True, False])
    assert r['lp_content'] == -0.3 and r['tf_match'] is False
    with pytest.raises(AssertionError):
        P.readouts([-0.1], [700], [True])


def test_interaction():
    single = {1: 0.1, 2: 0.2, 3: 0.05}
    additive = lambda s: sum(single.get(w, 0.0) for w in s)
    out = P.interaction(additive, frozenset(), [1, 2])
    assert out['excess'] == pytest.approx(0) and out['best_single'] == pytest.approx(0.2)
    synergy = lambda s: additive(s) + (0.5 if {1, 2} <= s else 0.0)
    assert P.interaction(synergy, frozenset(), [1, 2])['excess'] == pytest.approx(0.5)
    # Base: gains are measured over base, singles are base + one window.
    base = frozenset([3])
    out = P.interaction(synergy, base, [1, 2])
    assert out['joint_gain'] == pytest.approx(0.8) and out['sum_singles'] == pytest.approx(0.3)
