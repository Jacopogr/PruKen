"""Explicit sequence scores and frozen coalition protocol."""
from itertools import combinations
import math

KINDS=['uniform','diverse','question_top']
SEED=2026111605


def coalitions(groups):
    result=[(),tuple(range(576))]
    seen=set(result)
    for g in groups:
        for n in range(1,5):
            for s in combinations(sorted(g['tokens']),n):
                if s not in seen:result.append(s);seen.add(s)
    return result


def retained_conditions(example, manifest, groups, layer=None):
    """Use explicit visual sets when supplied by a controlled intervention."""
    if 'retained_sets' in example:
        key = 'context_retained_sets' if layer in manifest.get('context_layers', ()) else 'retained_sets'
        sets = [tuple(tokens) for tokens in example[key]]
        assert sets and len(set(sets)) == len(sets)
        assert all(tokens == tuple(sorted(set(tokens))) and all(0 <= i < 576 for i in tokens) for tokens in sets)
        assert () in sets and tuple(range(576)) in sets
        return sets
    sets = coalitions(groups)
    if manifest.get('complete_candidates_only', False):
        sets = [tokens for tokens in sets if len(tokens) in [0, 4, 576]]
    return sets


def sequence_scores(logps,ids):
    assert len(logps)==len(ids)>0 and all(math.isfinite(p) for p in logps)
    content=[p for p,i in zip(logps,ids) if i!=29871]
    return dict(first_probability=math.exp(logps[0]),reference_log_probability=sum(logps),
        mean_reference_log_probability=sum(logps)/len(logps),
        teacher_forced_mean_probability=sum(math.exp(x) for x in logps)/len(logps),
        mean_nonboundary_log_probability=sum(content)/len(content) if content else None)
