"""Finite-set EOS-terminated reference likelihood, never a full semantic class."""
import math


def logsumexp(values):
    peak=max(values)
    return peak+math.log(sum(math.exp(v-peak) for v in values))


def summarize(variants):
    assert variants and len({tuple(v['token_ids']) for v in variants})==len(variants)
    assert all(0<v['textvqa_weight']<=1 for v in variants)
    lp=[sum(v['logps']) for v in variants]
    return dict(variant_log_mass=logsumexp(lp),
        variant_log_weighted_mass=logsumexp([p+math.log(v['textvqa_weight']) for p,v in zip(lp,variants)]))
