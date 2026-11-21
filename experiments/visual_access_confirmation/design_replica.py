"""Reserve the entire unused tail of the previously shuffled annotation-only pool."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/window_interactions/visual_access'))
from measure import digest, read, measure_manifest
from design_cases import freeze

OUT=ROOT/'artifacts/visual-access-confirmation'
MANIFEST=OUT/'manifest.json'


def prepare():
    pool=ROOT/'experiments/measurement_confirmation/input500.json'
    data=read(pool)
    windows=read(ROOT/'experiments/window_interactions/cohorts.json')
    assert digest(pool)==windows['parent_sha256']
    source=data['examples']
    assert len(source)==500 and len({e['image_id'] for e in source})==500
    assert source[:200]==read(ROOT/'experiments/measurement_confirmation/input200.json')['examples']
    assert [e['image_id'] for e in source[200:400]]==windows['main_image_ids']
    old=set(data['excluded_images'])|{e['image_id'] for e in source[:400]}
    prior=ROOT/'experiments'
    for path in (prior/'textvqa20/subset.json',prior/'textvqa200/subset.json',
                 prior/'joint_coding/manifest.json',prior/'measurement_validity/manifest.json'):
        m=read(path)
        assert {e['image_id'] for e in m['examples']+m.get('diagnostic_examples',[])}<=old
    cohort=source[400:]
    assert len(cohort)==100 and all(e['image_id'] not in old for e in cohort)
    assert all(digest(ROOT/e['image_path'])==e['image_sha256'] for e in cohort)
    freeze(MANIFEST,dict(seed=data['seed'],max_new_tokens=data['max_new_tokens'],examples=cohort))
    freeze(HERE/'cohort.json',dict(parent_sha256=digest(pool),manifest_sha256=digest(MANIFEST),
            excluded_prior_images=len(old),questions=[e['question_id'] for e in cohort],
            images=[e['image_id'] for e in cohort]))
    print(f'{len(cohort)} images; disjoint from {len(old)} prior images; {digest(MANIFEST)}')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--run',type=Path)
    parser.add_argument('--precision',choices=('fp32','fp16'))
    a=parser.parse_args()
    if a.run is None:
        prepare()
    else:
        assert a.precision and digest(MANIFEST)==read(HERE/'cohort.json')['manifest_sha256']
        measure_manifest(a.run,a.precision,MANIFEST)
