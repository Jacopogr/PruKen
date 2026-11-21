"""Require audited numerical/sequence probe and record its measured cost projection."""
import argparse
import hashlib
import json
from pathlib import Path
from protocol import coalitions


def main():
    p=argparse.ArgumentParser();p.add_argument('probe',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    manifest=Path(__file__).with_name('manifest.json');m=json.loads(manifest.read_text())
    for name in ['results','precision-fp16','precision-fp32']:
        root=a.probe/name
        assert json.loads((root/'complete.json').read_text())['status']=='passed'
        assert json.loads((root/'audit.json').read_text())['status']=='passed'
        assert json.loads((root/'config.json').read_text())['manifest_sha256']==hashlib.sha256(manifest.read_bytes()).hexdigest()
    assert json.loads((a.probe/'precision-comparison.json').read_text())['status']=='passed'
    rows=[json.loads(x) for x in (a.probe/'results/conditions.jsonl').read_text().splitlines()]
    count=sum(len(coalitions(e['groups'])) for e in m['examples']+m['diagnostic_examples'])*len(m['layers'])
    mean=sum(x['teacher_seconds']+x['generation_seconds'] for x in rows)/len(rows)
    projection=mean*count
    assert 2*projection+600<6900,'Probe timing exceeds two-hour calibration budget with planned headroom; split or re-budget explicitly.'
    out=dict(status='passed',probe=str(a.probe),expected_conditions=count,measured_probe_mean_seconds=mean,
        linear_work_seconds=projection,twice_linear_plus_startup_seconds=2*projection+600,
        requested_walltime_seconds=7200,
        note='Stratified explored-image calibration; timing extrapolation not a guarantee. Numerical precision differences remain evidence, not assumed zero.')
    a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
