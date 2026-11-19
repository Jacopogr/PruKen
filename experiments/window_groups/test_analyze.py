import json
import math

import analyze as A

SUPER = (0, 5)   # the only superadditive set: +0.2 on p_first


def p_first(windows):
    return .1+.01*len(windows)+(.2 if tuple(windows) == SUPER else 0.)


def condition(windows):
    return dict(windows=list(windows), logprobs=[math.log(p_first(windows)), -1.], argmax_ok=[True, True])


def group(criterion, windows, draw=None):
    return dict(comparison='primary', start_label='high', start_rank=0, start_window=0,
                criterion=criterion, draw=draw, size=2, windows=list(windows))


def record(layer):
    sets = [(), (0,), (1,), (2,), (3,), (5,), (0, 1), (0, 5), (0, 2), (0, 3)]
    return dict(question_id=7, layer=layer, reference_ids=[500], context=[], skipped=[],
                groups=[group('spatial', (0, 1)), group('diverse', SUPER),
                        group('random', (0, 2), 0), group('random', (0, 3), 1)],
                conditions=[condition(s) for s in sets])


def test_analysis_on_synthetic_records(tmp_path):
    shard = tmp_path/'shard-0'
    shard.mkdir()
    (shard/'records.jsonl').write_text(''.join(json.dumps(record(layer))+'\n' for layer in [0, 1]))
    result = A.analyze([tmp_path], tmp_path/'out', expected_layers=[0, 1, 2])
    rows = [r for r in result['rows'] if r['readout'] == 'p_first' and r['layer'] == 0]
    by = {(r['criterion'], r['draw']): r for r in rows}
    assert abs(by[('spatial', None)]['excess']) < 1e-9
    assert abs(by[('diverse', None)]['excess']-.2) < 1e-9
    assert abs(by[('random', 0)]['excess']) < 1e-9 and abs(by[('random', 1)]['excess']) < 1e-9
    assert abs(by[('diverse', None)]['excess_vs_random']-.2) < 1e-9
    summary = {(s['layer'], s['criterion'], s['readout']): s for s in result['summary']}
    assert abs(summary[(0, 'diverse', 'p_first')]['mean_excess']-.2) < 1e-9
    assert summary[(0, 'random', 'p_first')]['n_examples'] == 1      # draws averaged per example
    assert result['completeness']['missing'] == [[7, 2]]
    assert not result['completeness']['complete']
    for name in ['group_metrics.csv', 'summary.csv', 'summary.json', 'completeness.json']:
        assert (tmp_path/'out'/name).exists()


def test_runner_records_cover_every_condition_the_analysis_needs(tmp_path, monkeypatch):
    """process() with a fake model module, then analysis: no condition may be missing."""
    import sys
    import types
    import numpy as np
    import run as R

    rng = np.random.default_rng(0)
    features = rng.normal(size=(P_NWIN, 8))
    fake = types.SimpleNamespace(
        prefix=lambda model, ex, layer: None,
        window_features=lambda h, ex: features,
        cosine=lambda f: (f/np.linalg.norm(f, axis=1, keepdims=True))@(f/np.linalg.norm(f, axis=1, keepdims=True)).T,
        pertinence=lambda model, h, ex, layer: rng.random(P_NWIN),
        synchronize=lambda: None,
        evaluate=lambda model, ex, h, layer, sets, budget=0: [
            dict(logprobs=[-3.+.01*len(s)+.001*sum(s)/(1+len(s)), -1.], argmax_ok=[True, True]) for s in sets])
    monkeypatch.setitem(sys.modules, 'model', fake)
    ex = types.SimpleNamespace(question_id=11, reference_ids=[500], width=300, height=200)
    record = R.process(None, ex, 2, 1024)
    assert {g['comparison'] for g in record['groups']} == {'primary', 'context'}
    assert len(record['groups']) == 2*81
    windows = [tuple(c['windows']) for c in record['conditions']]
    assert len(windows) == len(set(windows))                         # each set evaluated once
    rows = A.group_rows(record)                                      # KeyError if a condition is missing
    assert len(rows) == 2*81*6
    context_rows = [r for r in rows if r['comparison'] == 'context']
    assert all(set(g['windows']).isdisjoint(record['context']) for g in record['groups'] if g['comparison'] == 'context')
    assert context_rows


P_NWIN = 144
