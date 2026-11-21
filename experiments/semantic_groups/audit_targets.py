"""CPU-only SentencePiece audit of frozen targets; no change to the scoring rule."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sentencepiece as spm

ROOT=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser();p.add_argument('manifest',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();m=json.loads(a.manifest.read_text())
    models=json.loads((ROOT/'artifacts/models.json').read_text())
    tokenizer=Path(models['liuhaotian/llava-v1.5-7b']['path'])/'tokenizer.model'
    sp=spm.SentencePieceProcessor(model_file=str(tokenizer))
    rows=[]
    for e in m['examples']:
        ids=sp.encode(e['target_answer'])
        rows.append(dict(question_id=e['question_id'],target_answer=e['target_answer'],
            token_ids=ids,first_piece=sp.id_to_piece(ids[0]),first_piece_decoded=sp.decode(ids[:1])))
    rule=ROOT/'third_party/information-horizon/llava/eval/llava_tokenizer.py'
    report=dict(method='SentencePiece encoding of all frozen reference strings; event token IDs additionally verified in saved raw conditions.',
        questions=len(rows),initial_standalone_boundary=sum(r['token_ids'][0]==29871 for r in rows),
        first_piece_counts=dict(Counter(r['first_piece'] for r in rows)),examples=rows,
        tokenizer_sha256=hashlib.sha256(tokenizer.read_bytes()).hexdigest(),
        upstream_rule='llava/eval/llava_tokenizer.py: tokenizer.encode(gt_label, add_special_tokens=False)[0]',
        upstream_rule_sha256=hashlib.sha256(rule.read_bytes()).hexdigest())
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(f'{report["initial_standalone_boundary"]}/{len(rows)} targets begin with standalone boundary token 29871.')


if __name__=='__main__':main()
