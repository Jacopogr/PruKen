"""Freeze all decoded size-eight events and their powersets from the audited parent study."""
import csv
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from design import FULL, patches
from prepare import ROOT, STORE, freeze

OUT = ROOT / 'artifacts/window-subsets'


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def subsets(windows):
    return (s for n in range(len(windows) + 1) for s in combinations(sorted(windows), n))


def main():
    groups = []
    examples = []
    original = []
    novel = 0
    cohort = read(HERE.parent / 'cohorts.json')
    # Recreate inclusion for both candidate groups on every image directly from decoded outcomes.
    for line in (STORE / 'main-submissions.tsv').read_text().splitlines():
        stage, job = line.split()
        path = STORE / 'design' / (stage + '.json')
        manifest = read(path)
        folder = STORE / f'{stage}-{job}' / 'results'
        config = read(folder / 'config.json')
        assert config['manifest_sha256'] == digest(path) == cohort['manifests'][path.name]
        assert config['dtype'] == 'fp16' and config['backend'] == 'flash_attention_2'
        assert read(folder / 'audit.json')['status'] == 'passed'
        data = {}
        with (folder / 'conditions.jsonl').open() as stream:
            for line in stream:
                row = json.loads(line)
                if row['layer'] == 0:
                    key = row['question_id'], tuple(row['kept_visual_tokens'])
                    assert key not in data
                    data[key] = row
        for e in manifest['examples']:
            q = e['question_id']
            def score(tokens):
                return data[q, patches(tokens)]['textvqa_score']
            required = set()
            for repeat, windows in enumerate(e['window_design']['orders']):
                if score(windows) > score(()) and max(score([w]) for w in windows) <= score(()):
                    groups.append(dict(question=q, image=e['image_id'], repeat=repeat, windows=windows))
                    required.update(patches(s) for s in subsets(windows))
            if not required:
                continue
            novel += sum((q, key) not in data for key in required)
            required.add(FULL)
            for key in sorted(required):
                if (q, key) in data:
                    row = data[q, key]
                    original.append({k:row[k] for k in ('question_id','kept_visual_tokens','generated_token_ids',
                                                        'textvqa_score','variant_log_weighted_mass')})
            entry = {k:v for k,v in e.items() if k != 'context_retained_sets'}
            entry['retained_sets'] = sorted(required, key=lambda k:(len(k), k))
            examples.append(entry)
    with (STORE / 'analysis/group_effects.csv').open() as stream:
        flagged = {(int(r['question']), int(r['repeat']), r['windows']) for r in csv.DictReader(stream)
                   if r['kind']=='uniform' and r['layer']=='0' and r['size']=='8'
                   and r['metric']=='textvqa_score' and float(r['decoded_event'])==1}
    assert flagged == {(g['question'],g['repeat'],','.join(map(str,g['windows']))) for g in groups}
    assert len(examples)==14 and len(groups)==15 and novel==3659
    shards = {}
    for index in range(4):
        name = f'part-{index}'
        m = dict(manifest, examples=examples[index::4], layers=[0], context_layers=[],
                 profile='window_subsets', diagnostic_examples=[])
        path = OUT / (name + '.json')
        freeze(path, m)
        shards[name] = digest(path)
    freeze(OUT / 'overlap.json', original)
    selection = dict(groups=groups, shards=shards, overlap_sha256=digest(OUT/'overlap.json'),
                     new_subsets=novel, reused_subset_checks=len(original)-len(examples),
                     full_image_controls=len(examples))
    freeze(HERE / 'selection.json', selection)
    print({k:v for k,v in selection.items() if k not in ('groups','shards')})


if __name__ == '__main__':
    main()
