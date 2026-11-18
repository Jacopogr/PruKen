"""Independent CPU audit of quartet outputs, prompt policy and inclusion-exclusion."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from protocol import subsets,decompose,expected_prompt

def main():
 p=argparse.ArgumentParser();p.add_argument('results',type=Path)
 p.add_argument('--manifest',type=Path,default=Path(__file__).with_name('manifest.json'))
 a=p.parse_args();cfg=json.loads((a.results/'config.json').read_text());m=json.loads(a.manifest.read_text())
 ocr=m.get('ocr',False)
 assert isinstance(ocr,bool) and cfg['ocr']==ocr and cfg['group_size']==4
 assert cfg['manifest_sha256']==hashlib.sha256(a.manifest.read_bytes()).hexdigest()
 done=json.loads((a.results/'complete.json').read_text());assert done['status']=='passed'
 examples=m['examples'][:5] if cfg['mode']=='probe' else m['examples']
 layers=[0,24] if cfg['mode']=='probe' else m['layers']
 assert done['examples']==len(examples) and done['layers']==layers
 conditions=[json.loads(x) for x in (a.results/'conditions.jsonl').read_text().splitlines()]
 groups=[json.loads(x) for x in (a.results/'groups.jsonl').read_text().splitlines()]
 # Index first to keep auditing large runs linear in record count.
 ci={};gi={}
 for x in conditions:ci.setdefault((x['question_id'],x['layer']),[]).append(x)
 for x in groups:gi.setdefault((x['question_id'],x['layer']),[]).append(x)
 expected_units={(e['question_id'],k) for e in examples for k in layers}
 assert set(ci)==set(gi)==expected_units
 count=0;group_count=0
 for e in examples:
  assert e['prompt']==expected_prompt(e,ocr)
  selected=e['groups'] if cfg['mode']=='explore' else [next(g for g in e['groups'] if g['kind']==kind) for kind in m.get('probe_kinds',['local_2x2','separated'])]
  for k in layers:
   rows=ci[e['question_id'],k];actual=gi[e['question_id'],k]
   lookup={tuple(x['kept_visual_tokens']):x for x in rows}
   expected={ss for g in selected for ss in subsets(g['tokens'])}|{tuple(range(576))}
   assert len(rows)==len(lookup)==len(expected) and set(lookup)==expected
   assert len(actual)==len(selected)
   assert [(x['tokens'],x['kind']) for x in actual]==[(x['tokens'],x['kind']) for x in selected]
   target_ids=set();empty_length=lookup[()]['sequence_length']
   for tokens,x in lookup.items():
    assert ('Reference OCR token:' in x['rendered_prompt'])==ocr
    assert x['rendered_prompt'].endswith(e['prompt']+' ASSISTANT:')
    assert x['sequence_length']==empty_length+len(tokens) and x['visual_offset']==35
    assert x['image_id']==e['image_id'] and x['target_answer']==e['target_answer']
    assert x['target_token_ids'][0]==x['target_token_id']
    target_ids.add(tuple(x['target_token_ids']))
    assert 0<=x['probability']<=1 and math.isfinite(x['log_probability'])
    assert math.isclose(math.exp(x['log_probability']),x['probability'],rel_tol=1e-5,abs_tol=1e-10)
   assert len(target_ids)==1
   for g in actual:
    values={ss:lookup[ss]['probability'] for ss in subsets(g['tokens'])}
    d=decompose(g['tokens'],values,m['thresholds'])
    assert all(g[key]==value for key,value in d.items())
    assert g['empty_probability']==lookup[()]['probability']
    assert g['full_probability']==lookup[tuple(range(576))]['probability']
    # Sum all interaction orders reconstructs the joint gain.
    reconstructed=sum(g['singleton_gains'])+sum(t['effect'] for order in g['interactions_by_order'].values() for t in order)
    assert math.isclose(reconstructed,g['joint_gain'],abs_tol=1e-10)
    log4=sum((-1)**(4-len(ss))*lookup[ss]['log_probability'] for ss in subsets(g['tokens']))
    assert math.isclose(log4,g['log_probability_four_way'],abs_tol=1e-12)
   count+=len(rows);group_count+=len(actual)
 assert count==len(conditions)==done['conditions']
 assert group_count==len(groups)==done['groups']
 checks=json.loads((a.results/'validations.json').read_text())
 assert len(checks)==done['validated_full_suffixes']==len(expected_units)
 assert {(v['question_id'],v['layer']) for v in checks}==expected_units
 for v in checks:
  assert len(v['checks'])==(7 if cfg['mode']=='probe' else 1)
  for c in v['checks']:
   assert c['max_abs_logit_error']<=cfg['tolerances']['logits_max_abs']
   assert c['target_probability_error']<=cfg['tolerances']['target_probability_abs']
 report=dict(status='passed',ocr=ocr,questions=len(examples),conditions=count,groups=group_count,
  note='Complete subsets, explicit OCR prompt policy, frozen manifest, targets, positions, probabilities and exact interaction reconstruction verified. No GPU recomputation.')
 (a.results/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
