"""Sample a fresh cohort after excluding the full historical image union."""
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from freeze_cohort import ROOT, freeze_sample, read


if __name__ == "__main__":
    prior = HERE.parent / "first_token_case/input.json"
    digest = hashlib.sha256(prior.read_bytes()).hexdigest()
    assert digest == "ecea00d9d4e49dbf48e26e2a30913ece16b541ab5a77b30e7dd438f803c1444d"
    previous = read(prior)
    excluded = set(previous["excluded"]) | {e["image_id"] for e in previous["examples"]}
    assert len(excluded) == 2036
    freeze_sample(400, excluded, 2026112501, ROOT / "artifacts/criterion-depth/images",
                  HERE / "input.json", dict(prior_sha256=digest, layers=[3, 12, 20, 24], budget=72))
