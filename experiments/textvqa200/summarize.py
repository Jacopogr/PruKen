"""Verify the five paired runs and summarize measured pilot results."""
import argparse
import json
import math
from pathlib import Path
import statistics

RUNS = [('full', 'full', 0), ('divprune', 'divprune', 0)] + [
    (f'divprune_random-{s}', 'divprune_random', s) for s in range(3)]

def summarize(directory):
    rows, records, summaries = [], {}, []
    for folder, method, seed in RUNS:
        s = json.loads((directory/folder/'summary.json').read_text())
        r = json.loads((directory/folder/'per_example.json').read_text())
        answers = [json.loads(x) for x in (directory/folder/'answers.jsonl').read_text().splitlines()]
        assert (s['method'], s['seed'], s['count']) == (method, seed, 200)
        assert len(r) == len(answers) == 200
        assert len({x['question_id'] for x in r}) == 200
        pairs = [(x['image_id'], x['question_id'], x['rendered_prompt']) for x in r]
        if records:
            assert pairs == [(x['image_id'], x['question_id'], x['rendered_prompt']) for x in records['full']]
            assert [(x['question_id'], x['prompt']) for x in answers] == base_answers
            for key in ['subset_sha256', 'versions', 'gpu', 'precision', 'attention', 'generation', 'models']:
                assert s[key] == summaries[0][key], key
        else:
            base_answers = [(x['question_id'], x['prompt']) for x in answers]
        assert math.isclose(s['accuracy'], statistics.mean(x['score'] for x in r), abs_tol=1e-12)
        assert math.isclose(s['inference_seconds'], sum(x['inference_seconds'] for x in r), abs_tol=1e-9)
        for i, x in enumerate(r):
            base = records['full'][i] if records else x
            ntext = base['prefill_layer_lengths']['0']-576
            expected = {str(k):ntext+(576 if method=='full' else 284 if method=='divprune' or k<20 else 38) for k in range(32)}
            assert x['visual_offset']==35 and x['prefill_layer_lengths']==expected
            if method!='full':
                indices=x['kept_indices']['divprune']
                assert len(indices)==len(set(indices))==284 and all(0<=a<576 for a in indices)
                if method=='divprune_random':
                    # Same first-stage selection as the DivPrune-only control.
                    assert indices == records['divprune'][i]['kept_indices']['divprune']
                    stage2=x['kept_indices']['random']
                    assert len(stage2)==len(set(stage2))==38 and all(0<=a<284 for a in stage2)
                    assert x['kept_indices']['random_original_patches']==[sorted(indices)[a] for a in stage2]
        latency = [x['inference_seconds'] for x in r]
        rows.append(dict(run=folder, accuracy_percent=100*s['accuracy'], load_seconds=s['load_seconds'],
            inference_seconds=s['inference_seconds'], mean_ms=1000*statistics.mean(latency),
            median_ms=1000*statistics.median(latency),
            preprocessing_seconds=sum(x['preprocessing_seconds'] for x in r),
            peak_allocated_gib=s['peak_allocated_bytes']/2**30))
        records[folder] = r
        summaries.append(s)
    paired=[]
    for folder in records:
        for baseline in ['full','divprune']:
            if folder==baseline: continue
            diffs=[a['score']-b['score'] for a,b in zip(records[folder],records[baseline])]
            paired.append(dict(run=folder, baseline=baseline, delta_accuracy_pp=100*statistics.mean(diffs),
                better=sum(x>1e-12 for x in diffs), worse=sum(x < -1e-12 for x in diffs),
                equal=sum(abs(x)<=1e-12 for x in diffs)))
    result=dict(count=200, runs=rows, paired=paired,
        random_seed_mean_accuracy_percent=statistics.mean(x['accuracy_percent'] for x in rows[2:]),
        caveat='One uniform question sample, possibly repeated images; three random-pruning seeds are not independent dataset replicates. Descriptive comparisons only. Timings include audit hooks; load order and filesystem cache can affect measurements.')
    (directory/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('run',type=Path)
    args=parser.parse_args()
    print(json.dumps(summarize(args.run),indent=2))
