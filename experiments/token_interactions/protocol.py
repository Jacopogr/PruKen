"""Pure CPU utilities for the frozen pair experiment."""
import random

LAYERS = [0, 8, 16, 24, 28]
SEED = 20261115

def pairs_for(question_id):
    rng = random.Random(f'{SEED}:{question_id}')
    used, result = set(), []
    for kind in ['adjacent', 'separated']:
        while sum(x['kind']==kind for x in result) < 8:
            i,j = rng.sample(range(576),2)
            distance = abs(i//24-j//24)+abs(i%24-j%24)
            if (kind=='adjacent' and distance!=1) or (kind=='separated' and distance<12): continue
            if i in used or j in used: continue
            used.update([i,j]); result.append(dict(kind=kind,tokens=sorted([i,j])))
    return result

def interaction(f0, fi, fj, fij):
    return fij-fi-fj+f0

def positions_to_keep(length, offset, count, selected):
    assert len(selected)==len(set(selected)) and all(0<=i<count for i in selected)
    return list(range(offset))+[offset+i for i in sorted(selected)]+list(range(offset+count,length))
