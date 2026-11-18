"""Quartet geometry, OCR removal and exact coalition interaction arithmetic."""
from itertools import combinations
import random

LAYERS=[0,8,16,24,28]
SEED=2026111504

def without_ocr(prompt):
    lines=prompt.split('\n')
    assert len(lines)==3 and lines[1].startswith('Reference OCR token: ')
    assert lines[2]=='Answer the question using a single word or phrase.'
    return '\n'.join([lines[0],lines[2]])

def expected_prompt(example, ocr=False):
    source=example['source_prompt_with_ocr']
    stripped=without_ocr(source)  # Validate the exact source prompt format in both modes.
    return source if ocr else stripped

def subsets(group):
    return [tuple(s) for n in range(len(group)+1) for s in combinations(sorted(group),n)]

def groups_for(question_id):
    rng=random.Random(f'{SEED}:{question_id}')
    used=set();groups=[]
    for kind in ['local_2x2','separated']:
        for _ in range(4):
            for attempt in range(100000):
                if kind=='local_2x2':
                    r,c=rng.randrange(23),rng.randrange(23)
                    group=[24*r+c,24*r+c+1,24*(r+1)+c,24*(r+1)+c+1]
                else:
                    group=sorted(rng.sample(range(576),4))
                    if any(abs(i//24-j//24)+abs(i%24-j%24)<12 for i,j in combinations(group,2)):continue
                if used.intersection(group):continue
                used.update(group);groups.append(dict(kind=kind,tokens=sorted(group)));break
            else:raise RuntimeError('Failed to select quartet')
    return groups

def decompose(group,values,thresholds):
    group=tuple(sorted(group));ss=subsets(group);f0=values[()]
    singletons=[values[(i,)]-f0 for i in group]
    terms={}
    for n in [2,3,4]:
        terms[str(n)]=[dict(tokens=list(s),effect=sum((-1)**(n-len(t))*values[t] for t in subsets(s))) for s in combinations(group,n)]
    joint=values[group]-f0
    excess=joint-sum(singletons)
    proper=max(abs(values[s]-f0) for s in ss if 0<len(s)<4)
    return dict(singleton_gains=singletons,joint_gain=joint,additive_excess=excess,
        pure_four_way=terms['4'][0]['effect'],interactions_by_order=terms,
        max_abs_proper_subset_gain=proper,
        low_singletons_high_joint=(max(abs(x) for x in singletons)<thresholds['singleton_abs']
            and joint>thresholds['joint_gain'] and excess>thresholds['interaction']),
        low_all_proper_high_joint=(proper<thresholds['singleton_abs'] and joint>thresholds['joint_gain']
            and terms['4'][0]['effect']>thresholds['interaction']))

def positions_to_keep(length,offset,count,selected):
    assert len(selected)==len(set(selected)) and all(0<=i<count for i in selected)
    return list(range(offset))+[offset+i for i in sorted(selected)]+list(range(offset+count,length))
