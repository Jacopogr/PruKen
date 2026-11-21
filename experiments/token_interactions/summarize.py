"""Descriptive interaction summaries; pair records are not independent samples."""
import argparse
import json
from pathlib import Path
import statistics

def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);a=p.parse_args()
    complete=json.loads((a.results/'complete.json').read_text())
    assert complete['status']=='passed'
    records=[json.loads(x) for x in (a.results/'pairs.jsonl').read_text().splitlines()]
    assert len(records)==complete['pairs']
    rows=[]
    for k in complete['layers']:
      for kind in ['adjacent','separated']:
        r=[x for x in records if x['layer']==k and x['kind']==kind]
        image_means={}
        for x in r:image_means.setdefault(x['image_id'],[]).append(x['interaction'])
        rows.append(dict(layer=k,kind=kind,questions=len({x['question_id'] for x in r}),
            images=len(image_means),pairs=len(r),mean_interaction=statistics.mean(x['interaction'] for x in r),
            mean_absolute_interaction=statistics.mean(abs(x['interaction']) for x in r),
            median_interaction=statistics.median(x['interaction'] for x in r),
            mean_over_image_means=statistics.mean(statistics.mean(v) for v in image_means.values()),
            low_isolated_high_joint=sum(x['low_isolated_high_joint'] for x in r),
            max_interaction=max(x['interaction'] for x in r)))
    conditions=[json.loads(x) for x in (a.results/'conditions.jsonl').read_text().splitlines()]
    assert len(conditions)==complete['conditions']
    validations=json.loads((a.results/'validations.json').read_text())
    assert len(validations)==complete['validated_full_suffixes']
    result=dict(mode=complete['mode'],rows=rows,conditions=len(conditions),
        measured_suffix_seconds=sum(x['seconds'] for x in conditions),
        max_validation_logit_error=max(c['max_abs_logit_error'] for v in validations for c in v['checks']),
        max_validation_probability_error=max(c['target_probability_error'] for v in validations for c in v['checks']),
        caveat='Descriptive probability-scale functional interactions conditional on unchanged text states and supplied OCR. No PID/synergy or significance claim. Fixed thresholds, all pairs retained.')
    (a.results/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
