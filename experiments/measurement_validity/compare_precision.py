"""Matched backend/precision diagnostics on the two prespecified probe images."""
import argparse
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);a=p.parse_args()
    data=[]
    for name in ['results','precision-fp16','precision-fp32']:
        root=a.run/name
        assert json.loads((root/'audit.json').read_text())['status']=='passed'
        data.append({(r['question_id'],r['layer'],tuple(r['kept_visual_tokens'])):r for r in
            (json.loads(line) for line in (root/'conditions.jsonl').read_text().splitlines())})
    assert data[1].keys()==data[2].keys() and data[1].keys()<=data[0].keys()
    comparisons=[]
    for left,right,label in [(0,1,'FP16 eager minus FP16 FlashAttention'),(1,2,'FP32 eager minus FP16 eager')]:
        metrics={}
        for metric in ['first_probability','reference_log_probability','mean_reference_log_probability','teacher_forced_mean_probability']:
            diffs=[data[right][key][metric]-data[left][key][metric] for key in data[1]]
            metrics[metric]=dict(max_abs_difference=max(map(abs,diffs)),mean_difference=sum(diffs)/len(diffs))
        comparisons.append(dict(comparison=label,conditions=len(data[1]),metrics=metrics))
    report=dict(status='passed',comparisons=comparisons,note='Descriptive numerical sensitivity on two outcome-blind images and one quartet each at 0/24; does not establish a universal error bound.')
    (a.run/'precision-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
