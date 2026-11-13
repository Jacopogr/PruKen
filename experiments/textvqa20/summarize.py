"""Summarize completed runs; project cost using measured per-example latency."""
import argparse
import json
from pathlib import Path
import statistics
p = argparse.ArgumentParser()
p.add_argument('run', type=Path)
p.add_argument('--examples', type=int, default=5000)
a = p.parse_args()
rows = []
for path in sorted(a.run.glob('*/summary.json')):
    s = json.loads(path.read_text())
    examples = json.loads((path.parent/'per_example.json').read_text())
    latency = [e['inference_seconds'] for e in examples]
    rows.append(dict(method=s['method'], seed=s['seed'], accuracy_percent=100*s['accuracy'],
        load_seconds=s['load_seconds'], mean_inference_seconds=statistics.mean(latency),
        median_inference_seconds=statistics.median(latency),
        mean_preprocessing_seconds=statistics.mean(e['preprocessing_seconds'] for e in examples),
        peak_allocated_gib=s['peak_allocated_bytes']/2**30,
        projected_inference_hours=a.examples*statistics.mean(latency)/3600))
assert len(rows) == 4, 'Need full baseline and all three pruning seeds'
assert {r['seed'] for r in rows if r['method']=='divprune_random'} == {0,1,2}
result = dict(examples_projected=a.examples, runs=rows,
    projected_total_inference_hours=sum(r['projected_inference_hours'] for r in rows),
    caveat='Linear estimate from 20 nonrepresentative examples; excludes queue, setup, warmup and I/O. Exclusive PBS allocation reserves two GPUs.')
(a.run/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
