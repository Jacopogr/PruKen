"""Fix a disjoint cohort and select outcome-blind historical integration checks."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'criterion_budget'))
from freeze_cohort import ROOT, freeze_sample, read, save
from design import simple_paths

old = read(HERE.parent / 'criterion_budget/input.json')
excluded = set(old['excluded']) | {e['image_id'] for e in old['examples']}
assert len(excluded) == 1652
checks = []
for n_initials in (1, 2):
    pool = [e for e in old['examples'] if len({p[0] for p in simple_paths(e)}) == n_initials]
    checks.extend(pool[:4])
assert len(checks) == 8
save(HERE/'checks.json', dict(stage='checks', examples=checks))
freeze_sample(384, excluded, 2026112302, ROOT/'artifacts/first-token-case/images',
              HERE/'input.json', dict(stage='main', layers=[3], budget=72))
