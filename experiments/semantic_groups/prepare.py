"""Freeze word candidates/eligibility without reading answers or model effects."""
import hashlib
import json
from pathlib import Path
from policies import SEED, select_words

ROOT=Path(__file__).resolve().parents[2]


def main():
    base=ROOT/'experiments/representation_groups_ocr/manifest.json'
    ocr_path=ROOT/'artifacts/TextVQA_Rosetta_OCR_v0.2_val.json'
    m=json.loads(base.read_text())
    ocr={x['image_id']:x for x in json.loads(ocr_path.read_text())['data']}
    ann={x['image_id']:x for x in json.loads((ROOT/'artifacts/TextVQA_0.5.1_val.json').read_text())['data']}
    from PIL import Image
    eligible=[];ineligible=[]
    for e in m['examples']:
        a=ann[e['image_id']]
        with Image.open(ROOT/'artifacts/textvqa200/images'/(e['image_id']+'.jpg')) as im:
            assert im.size==(a['image_width'],a['image_height'])
        words=select_words(ocr[e['image_id']]['ocr_info'],a['image_width'],a['image_height'],e['question_id'])
        e['same_word_eligible']=bool(words)
        e['groups'].extend(words)
        (eligible if words else ineligible).append(e)
    assert len(eligible)>=5
    m['examples']=eligible+ineligible  # Probe first five eligible; no main example is dropped.
    m['probe_kinds']=['uniform','local_2x2','similar','diverse','question_top','question_diverse','same_word']
    m['seed']=SEED
    m['note']='All 200 OCR examples; question criteria on every example; same-word criterion only on predefined eligible examples. Groups frozen before interventions.'
    m['semantic_selection']=dict(seed=SEED,word_eligible_questions=len(eligible),
        word_eligible_images=len({e['image_id'] for e in eligible}),
        eligible_question_ids=[e['question_id'] for e in eligible],
        source_manifest_sha256=hashlib.sha256(base.read_bytes()).hexdigest(),
        ocr_sha256=hashlib.sha256(ocr_path.read_bytes()).hexdigest(),
        ocr_source='https://dl.fbaipublicfiles.com/textvqa/data/TextVQA_Rosetta_OCR_v0.2_val.json',
        license='TextVQA CC BY 4.0; Singh et al. (2019); Rosetta OCR v0.2',
        projection='Square-pad with floor offsets, resize to 336, 24x24 patch centers; original image dimensions verified',
        word_selection='Two random eligible distinct quartets per question; four spatially spread patch centers inside each axis-aligned word box; no answer matching',
        question_layer=2,question_pool=64)
    target=Path(__file__).with_name('input_manifest.json')
    if target.exists(): assert json.loads(target.read_text())==m
    target.write_text(json.dumps(m,indent=2)+'\n')
    print(f'Frozen all 200 questions; same-word eligible: {len(eligible)} questions / {m["semantic_selection"]["word_eligible_images"]} images')


if __name__=='__main__':main()
