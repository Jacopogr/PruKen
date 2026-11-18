"""Matched group effects across arithmetic profiles, no automatic stability bound."""
import argparse
import json
from pathlib import Path
import numpy as np
from analyze import METRICS


def main():
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);a=p.parse_args()
    paths=['main','fp16-eager','fp32-eager'];maps=[]
    for profile in paths:
        path=a.run/f'analysis-{profile}'/'groups.jsonl'
        maps.append({(g['question_id'],g['layer'],g['kind'],g['repeat']):g for g in
                     (json.loads(s) for s in path.read_text().splitlines())})
    assert maps[1].keys()==maps[2].keys() and maps[1].keys()<=maps[0].keys()
    keys=list(maps[1]);assert len(keys)==48
    comparisons=[]
    for left,right,label in [(0,1,'FP16 eager minus FP16 FlashAttention'),(1,2,'FP32 eager minus FP16 eager')]:
        metrics={}
        for metric in METRICS:
            metrics[metric]={}
            for effect in ['gain','excess','four_way']:
                values=[maps[right][k]['effects'][metric][effect]-maps[left][k]['effects'][metric][effect] for k in keys]
                metrics[metric][effect]=dict(max_abs_difference=max(map(abs,values)),median_abs_difference=float(np.median(np.abs(values))),
                    mean_difference=float(np.mean(values)),sign_changes=int(sum(np.sign(maps[left][k]['effects'][metric][effect])!=np.sign(maps[right][k]['effects'][metric][effect]) for k in keys)))
        flags={name:dict(left=sum(maps[left][k][name] for k in keys),right=sum(maps[right][k][name] for k in keys),
                    changes=sum(maps[left][k][name]!=maps[right][k][name] for k in keys))
               for name in ['decoded_complementarity','joint_beats_every_proper','historical_first_event']}
        comparisons.append(dict(comparison=label,group_depth_records=len(keys),metrics=metrics,flags=flags))
    report=dict(status='passed',images=4,layers=[0,24],comparisons=comparisons,
        note='Outcome-blind numerical subset of explored-image calibration. Sign changes near zero are exported, not classified as meaningful instability by themselves. No global precision bound, no confirmation of untested events.')
    (a.run/'numerical-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
