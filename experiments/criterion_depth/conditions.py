"""Selection rules shared by measurement and the independent score audit."""
from pathlib import Path
import sys
import random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from design import SEED, WINDOWS, ranking

DEPTHS = (3, 12, 20, 24)


def selections(question, maps):
    result = {name: tuple(sorted(ranking(maps[name])[:72])) for name in ("B", "C")}
    for seed in range(3):
        rng = random.Random(f"{SEED}:{question}:{seed}")
        windows = rng.sample(range(144), 144)[:18]
        result[f"random{seed}"] = tuple(sorted(t for w in windows for t in WINDOWS[w]))
    result["empty"] = ()
    return result
