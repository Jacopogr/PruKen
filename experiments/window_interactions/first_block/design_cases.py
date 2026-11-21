"""Freeze all minimum-size improving sets shared by both parent profiles at K=0."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'minimal_subsets'))
from prepare_cases import ROOT, STORE, OUT as PARENT, FULL, digest, freeze, patches, read, subsets

OUT = ROOT/'artifacts/window-first-block'
MANIFEST = OUT/'manifest.json'


def main():
    previous = PARENT/'analysis/minima.json'
    data = read(previous)
    parent_selection = read(HERE.parent/'minimal_subsets/selection.json')
    cases = []
    examples = []
    shared_at_one = 0
    for name, job in data['jobs'].items():
        path = PARENT/(name+'.json')
        assert digest(path) == parent_selection['shards'][name]
        m = read(path)
        for p in ('fp16','fp32'):
            base = PARENT/f'{name}-{job}'/p
            assert read(base/'audit.json')['status']=='passed'
            assert read(base/'config.json')['manifest_sha256']==digest(path)
        for e in m['examples']:
            for case in data['cases']:
                a,b = case['fp16'],case['fp32']
                if e['question_id']!=case['question'] or not (a['event'] and b['event']):
                    continue
                if min(a['min_improve'],b['min_improve'])<3:
                    continue
                common = sorted(set(map(tuple,a['improve_sets'])) & set(map(tuple,b['improve_sets'])))
                assert common and all(len(s)==a['min_improve']==b['min_improve'] for s in common)
                required = {patches(s) for windows in common for s in subsets(windows)} | {FULL}
                from design import retained
                shared_at_one += len(required.intersection(retained(e['window_design'],1)))
                cases.append(dict(question=e['question_id'],image=e['image_id'],parent_group=case['windows'],
                                  repeat=case['repeat'],minimum_sets=common))
                examples.append(dict(e,retained_sets=sorted(required,key=lambda s:(len(s),s))))
    assert len({e['image_id'] for e in examples})==len(cases)==7
    assert sum(len(c['minimum_sets']) for c in cases)==22
    manifest = dict(m,examples=examples,profile='first_block',layers=[0,1])
    freeze(MANIFEST, manifest)
    count = sum(len(e['retained_sets']) for e in examples)
    freeze(HERE/'selection.json',dict(cases=cases,conditions_per_layer=count,
           historical_fp16_layer1=shared_at_one,parent_minima_sha256=digest(previous),manifest_sha256=digest(MANIFEST)))
    print(f'{len(cases)} images, 22 sets, {count} conditions at each boundary, {shared_at_one} already measured at K=1 in FP16')


if __name__=='__main__':
    main()
