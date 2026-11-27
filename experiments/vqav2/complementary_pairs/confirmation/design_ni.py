"""Size the paired K24 non-inferiority study without reading confirmation outcomes."""
from functools import lru_cache
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MARGIN = .02


@lru_cache(None)
def upper(count, n):
    """One-sided 97.5% Clopper-Pearson upper bound."""
    if count == n:
        return 1.
    low, high = count/n, 1.
    coeff = math.lgamma(n+1)-math.lgamma(count+1)-math.lgamma(n-count+1)
    for _ in range(42):
        p = (low+high)/2
        term = math.exp(coeff+count*math.log(p)+(n-count)*math.log1p(-p))
        cdf = term
        for k in range(count, 0, -1):
            term *= k/(n-k+1)*(1-p)/p
            cdf += term
            if term < 1e-14:
                break
        if cdf > .025:
            low = p
        else:
            high = p
    return high


def bound(lost, gained, n):
    d = lost+gained
    return upper(d,n)*max(0., 2*upper(lost,d)-1)


def plan():
    rng = np.random.default_rng(2026112702)
    pilot = json.loads((HERE.parents[3]/"artifacts/vqav2-pairs/669500.hpc3-head1.unitn.it/summary.json").read_text())
    scenarios = [pilot["discordant"]/80, pilot["discordance_ci95"][1]]
    grid = []
    for n in range(400, 4001, 200):
        power = []
        for q in scenarios:
            disc = rng.binomial(n,q,20000)
            lost = rng.binomial(disc,.5)
            cases, freq = np.unique(np.stack([lost,disc-lost],axis=1),axis=0,return_counts=True)
            passes = sum(f for (l,g),f in zip(cases,freq) if bound(int(l),int(g),n)<MARGIN)
            power.append(passes/len(disc))
        grid.append(dict(n=n,power=power))
        if min(power) >= .905:
            return dict(n=n, margin=MARGIN, discordance=scenarios, simulations=20000, grid=grid)
    raise ValueError("Power target not reached")


if __name__=="__main__":
    result = plan()
    (HERE/"sizing.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result["grid"][-1])
