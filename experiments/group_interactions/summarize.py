"""Descriptive summaries of exact subset effects; no independent-pair inference."""
import argparse
import json
from pathlib import Path
import statistics

def main():
 p=argparse.ArgumentParser();p.add_argument('results',type=Path);a=p.parse_args()
 done=json.loads((a.results/'complete.json').read_text());assert done['status']=='passed'
 cfg=json.loads((a.results/'config.json').read_text())
 groups=[json.loads(x) for x in (a.results/'groups.jsonl').read_text().splitlines()]
 assert len(groups)==done['groups']
 rows=[]
 for k in done['layers']:
  for kind in sorted({x['kind'] for x in groups}):
   r=[x for x in groups if x['layer']==k and x['kind']==kind]
   by_image={}
   for x in r:by_image.setdefault(x['image_id'],[]).append(x['pure_four_way'])
   rows.append(dict(layer=k,kind=kind,groups=len(r),questions=len({x['question_id'] for x in r}),images=len(by_image),
    mean_abs_singleton_gain=statistics.mean(abs(v) for x in r for v in x['singleton_gains']),
    mean_joint_gain=statistics.mean(x['joint_gain'] for x in r),
    mean_abs_additive_excess=statistics.mean(abs(x['additive_excess']) for x in r),
    mean_abs_four_way=statistics.mean(abs(x['pure_four_way']) for x in r),
    mean_four_way_over_images=statistics.mean(statistics.mean(v) for v in by_image.values()),
    max_positive_four_way=max(x['pure_four_way'] for x in r),
    low_singletons_high_joint=sum(x['low_singletons_high_joint'] for x in r),
    low_all_proper_high_joint=sum(x['low_all_proper_high_joint'] for x in r),
    mean_abs_interaction_by_order={n:statistics.mean(abs(t['effect']) for x in r for t in x['interactions_by_order'][n]) for n in ['2','3','4']}))
 conditions=[json.loads(x) for x in (a.results/'conditions.jsonl').read_text().splitlines()]
 assert len(conditions)==done['conditions']
 checks=json.loads((a.results/'validations.json').read_text())
 out=dict(mode=done['mode'],ocr=cfg['ocr'],group_size=4,rows=rows,conditions=len(conditions),
  measured_suffix_seconds=sum(x['seconds'] for x in conditions),
  max_validation_logit_error=max(c['max_abs_logit_error'] for v in checks for c in v['checks']),
  max_validation_probability_error=max(c['target_probability_error'] for v in checks for c in v['checks']),
  caveat=('Reference OCR supplied in prompt. ' if cfg['ocr'] else 'No reference OCR supplied in prompt. ')+
  'Text states still carry earlier image evidence. Conditional probability-scale functional interactions, not Shannon/PID synergy. Candidates/thresholds fixed, no significance claim. Compare OCR modes only with matched groups, targets and scoring.')
 (a.results/'summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
