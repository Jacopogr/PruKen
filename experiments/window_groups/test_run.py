import json

import run as R


def test_completed_keys_ignores_truncated_line(tmp_path):
    path = tmp_path/'records.jsonl'
    path.write_text(json.dumps(dict(question_id=1, layer=0))+'\n'
                    + json.dumps(dict(question_id=1, layer=2))+'\n'
                    + '{"question_id": 2, "lay')
    assert R.completed_keys(path) == {(1, 0), (1, 2)}
    assert R.completed_keys(tmp_path/'missing.jsonl') == set()


def test_plan_sets_distinct_and_with_context():
    groups = [dict(comparison='primary', windows=[3, 5]),
              dict(comparison='primary', windows=[3, 5]),          # duplicate across criteria
              dict(comparison='primary', windows=[1, 3, 5, 7]),
              dict(comparison='context', windows=[20, 30])]
    context = [10, 11, 12, 13]
    sets = R.plan_sets(groups, context, eligible=[10, 11, 12, 13, 20, 30])
    assert len(sets) == len(set(sets))
    assert all(list(s) == sorted(s) for s in sets)
    assert (3, 5) in sets and (1, 3, 5, 7) in sets
    assert (10, 11, 12, 13, 20, 30) in sets                       # context ∪ group
    assert (10, 11, 12, 13) in sets                               # context alone
    assert (10, 11, 12, 13, 20) in sets and (10, 11, 12, 13, 30) in sets  # context singles
    assert (20, 30) not in sets                                   # context groups only with context


def test_single_gains_and_condition_lookup():
    void = dict(windows=[], logprobs=[-2.0, -1.0], argmax_ok=[False, True])
    one = dict(windows=[4], logprobs=[-1.0, -1.0], argmax_ok=[True, True])
    table = R.condition_table([void, one])
    assert table[()] is void and table[(4,)] is one
    gains = R.single_gains(table, base=(), windows=[4])
    assert abs(gains[4]-(0.36787944-0.13533528)) < 1e-6


def test_append_after_truncated_line_keeps_new_record(tmp_path):
    path = tmp_path/'records.jsonl'
    path.write_text(json.dumps(dict(question_id=1, layer=0))+'\n'+'{"question_id": 1, "lay')
    R.prepare_append(path)
    with path.open('a') as out:
        out.write(json.dumps(dict(question_id=1, layer=1))+'\n')
    assert R.completed_keys(path) == {(1, 0), (1, 1)}
    R.prepare_append(tmp_path/'new.jsonl')          # missing file: no error
