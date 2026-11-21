"""CPU audit of candidate counts, frozen controls, word geometry and relevance ranks."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from policies import select_words

ROOT=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser();p.add_argument('manifest',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();m=json.loads(a.manifest.read_text())
    base=json.loads(Path(__file__).with_name('input_manifest.json').read_text())
    lookup={e['question_id']:e for e in base['examples']}
    ocr_path=ROOT/'artifacts/TextVQA_Rosetta_OCR_v0.2_val.json'
    assert hashlib.sha256(ocr_path.read_bytes()).hexdigest()==m['semantic_selection']['ocr_sha256']
    ocr={r['image_id']:r for r in json.loads(ocr_path.read_text())['data']}
    ann={r['image_id']:r for r in json.loads((ROOT/'artifacts/TextVQA_0.5.1_val.json').read_text())['data']}
    count=0
    for e in m['examples']:
        old=lookup[e['question_id']]
        for key,value in old.items():
            if key!='groups':assert e[key]==value,key
        assert e['groups'][:len(old['groups'])]==old['groups']
        assert len(e['groups'])==len(old['groups'])+4
        dims=ann[e['image_id']]
        word=select_words(ocr[e['image_id']]['ocr_info'],dims['image_width'],dims['image_height'],e['question_id'])
        assert word==[g for g in e['groups'] if g['kind']=='same_word']
        q=e['question_selection'];s=np.asarray(q['scores']);rank=np.argsort(-s,kind='stable').tolist()
        assert s.shape==(576,) and np.isfinite(s).all() and (s>=0).all() and s.sum()<=1.00001
        assert q['decoded_question']==e['prompt'].split('\n')[0] and min(q['query_positions'])>=611
        assert q['sdpa_max_abs_error']<5e-5
        top=[g for g in e['groups'] if g['kind']=='question_top']
        assert [g['tokens'] for g in top]==[sorted(rank[:4]),sorted(rank[4:8])]
        diverse=[g for g in e['groups'] if g['kind']=='question_diverse']
        assert len(diverse)==2 and not set(diverse[0]['tokens'])&set(diverse[1]['tokens'])
        for g in diverse:assert set(g['tokens'])<=set(rank[:64])
        for g in e['groups']:
            assert len(set(g['tokens']))==4 and g['tokens']==sorted(g['tokens']) and all(0<=i<576 for i in g['tokens'])
        count+=len(e['groups'])
    report=dict(status='passed',questions=len(m['examples']),candidate_groups=count,
        word_eligible_questions=sum(e['same_word_eligible'] for e in m['examples']),
        note='Controls/targets/prompts unchanged; word selection independently recomputed from official boxes; question top ranks/pool/counts verified. Greedy cosine selection has synthetic CPU tests; no independent model feature recomputation in this audit.')
    a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
