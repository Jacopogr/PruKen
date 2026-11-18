"""Verify the TextVQA-400 full-model run and list examples usable for the interaction pilot.

Checks the run against the manifest, compares the 200 shared questions with the
archived textvqa200 full-model answers, and writes score-1 examples in sample order.
"""
import argparse
import json
import math
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT/'experiments/textvqa200/results/2026-11-15/full'

def load(folder):
    summary = json.loads((folder/'summary.json').read_text())
    records = json.loads((folder/'per_example.json').read_text())
    answers = [json.loads(x) for x in (folder/'answers.jsonl').read_text().splitlines()]
    return summary, records, answers

def main(run):
    manifest = json.loads((ROOT/'experiments/textvqa400/subset.json').read_text())
    summary, records, answers = load(run/'full')
    assert manifest['count'] == 400
    assert (summary['method'], summary['count']) == ('full', 400)
    assert summary['subset_sha256'] == manifest['subset_sha256']
    assert len(records) == len(answers) == 400
    assert [x['question_id'] for x in records] == [x['question_id'] for x in manifest['examples']]
    assert [x['question_id'] for x in answers] == [x['image_id'] for x in records]
    assert math.isclose(summary['accuracy'], statistics.mean(x['score'] for x in records), abs_tol=1e-12)
    for x in records:
        ntext = x['prefill_layer_lengths']['0']-576
        assert x['visual_offset'] == 35
        assert x['prefill_layer_lengths'] == {str(k): ntext+576 for k in range(32)}

    # Same model and settings on the shared 200 questions: answers should match the archive.
    _, old_records, old_answers = load(PILOT)
    old = {r['question_id']: (r['score'], a['text']) for r, a in zip(old_records, old_answers)}
    shared = [(r['question_id'], r['score'], a['text']) for r, a in zip(records, answers) if r['question_id'] in old]
    assert len(shared) == 200
    changed = [dict(question_id=q, old_text=old[q][1], new_text=t, old_score=old[q][0], new_score=s)
               for q, s, t in shared if (s, t) != old[q]]

    # Runs from before the token-id fix only have the answer text; they stay readable
    # but cannot serve as teacher-forcing references (re-tokenizing is not equivalent).
    has_ids = all('reference_ids' in r for r in records)
    if not has_ids:
        print('WARNING: no generated token ids in this run; rerun the full model before using '
              'score1_examples.json as teacher-forcing references.')

    manifest_by_id = {x['question_id']: x for x in manifest['examples']}
    usable = []
    for r, a in zip(records, answers):
        if r['score'] < 1 - 1e-9:
            continue
        entry = dict(question_id=r['question_id'], image_id=r['image_id'], score=r['score'],
                     answer=a['text'], prompt=a['prompt'], rendered_prompt=r['rendered_prompt'],
                     output_tokens=r['output_tokens'],
                     in_textvqa200=manifest_by_id[r['question_id']]['in_textvqa200'])
        if has_ids:
            assert r['reference_ids'], f"empty reference for score-1 question {r['question_id']}"
            entry.update(reference_ids=r['reference_ids'], output_ids=r['output_ids'],
                         retokenization_matches=r['retokenization_matches'])
        usable.append(entry)
    scores = [round(x['score'], 2) for x in records]
    result = dict(run=str(run), pbs_job=summary['pbs_job'], count=400,
        accuracy_percent=100*summary['accuracy'],
        score_distribution={str(v): scores.count(v) for v in sorted(set(scores))},
        score1_total=len(usable), score1_in_textvqa200=sum(x['in_textvqa200'] for x in usable),
        textvqa200_shared_identical=200-len(changed), textvqa200_shared_changed=changed,
        token_ids_available=has_ids,
        score1_retokenization_mismatches=sum(not x['retokenization_matches'] for x in usable) if has_ids else None,
        criterion='full-model official TextVQA score == 1 (at least 4 of 10 annotators agree); sample order')
    (run/'selection.json').write_text(json.dumps(result, indent=2)+'\n')
    (run/'score1_examples.json').write_text(json.dumps(usable, indent=2)+'\n')
    printable = {k: v for k, v in result.items() if k != 'textvqa200_shared_changed'}
    printable['textvqa200_shared_changed'] = len(changed)
    print(json.dumps(printable, indent=2))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('run', type=Path)
    main(parser.parse_args().run)
