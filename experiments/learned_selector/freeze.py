"""Draw the prospective test cohort without looking at model outcomes."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from freeze_cohort import ROOT, freeze_sample, read

if __name__ == "__main__":
    prior = read(HERE.parent / "criterion_depth/input.json")
    excluded = set(prior["excluded"]) | {e["image_id"] for e in prior["examples"]}
    assert len(excluded) == 2436
    freeze_sample(400, excluded, 2026112602, ROOT / "artifacts/learned-selector/images",
                  HERE / "input.json", dict(stage="test", layers=[3], budget=72))
