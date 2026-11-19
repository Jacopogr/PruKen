import probe


def test_budget_from_measured_seconds():
    b = probe.budget([60., 60., 60.], layers=[0, 1, 2, 4, 8])
    assert abs(b['projected_hours']-17.0) < 1e-9          # 60 s x 204 x 5 layers
    assert b['recommended_shards'] == 5                    # ceil(1.5 x 17 / 6)
    assert b['walltime'] == '05:21:00' and b['fits']       # 1.5 x 17 / 5 + 0.25 h


def test_budget_caps_walltime():
    b = probe.budget([600.], layers=[0, 1, 2, 4, 8], shards=2)
    assert b['walltime'] == '07:59:00' and not b['fits']
