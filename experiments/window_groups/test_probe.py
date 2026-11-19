import probe


def test_budget_from_measured_seconds():
    b = probe.budget([60., 60., 60.], layers=[0, 1, 2, 4, 8])
    assert abs(b['projected_hours']-17.0) < 1e-9          # 60 s x 204 x 5 layers
    assert b['recommended_shards'] == 5                    # ceil(1.5 x 17 / 6)
    assert b['walltime'] == '05:21:00' and b['fits']       # 1.5 x 17 / 5 + 0.25 h


def test_budget_caps_walltime():
    b = probe.budget([600.], layers=[0, 1, 2, 4, 8], shards=2)
    assert b['walltime'] == '07:59:00' and not b['fits']


def test_probe_sets_exercise_real_batches():
    import random
    sets, checked = probe.test_sets(random.Random(0))
    sizes = {}
    for s in sets:
        sizes[len(s)] = sizes.get(len(s), 0)+1
    assert sizes[0] == 1 and sizes[1] == 144                    # the production singles batch
    assert all(sizes[k] >= 8 for k in (2, 4, 8, 12))            # B > 1 for every group size
    assert len(set(sets)) == len(sets)
    assert set(checked) <= set(sets) and () in checked
    assert sum(len(s) == 1 for s in checked) >= 4 and sum(len(s) == 8 for s in checked) >= 4
