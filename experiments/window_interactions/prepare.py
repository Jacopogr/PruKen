"""Materialize outcome-blind manifests for the pilot and twenty main shards."""
import hashlib
import json
import os
import random
import tempfile
from pathlib import Path

from design import CONTEXT_LAYERS, LAYERS, SEED, candidates, retained

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STORE = ROOT / 'artifacts/window-study'
DESIGN = STORE / 'design'


def freeze(path, obj):
    data = (json.dumps(obj, separators=(',', ':'), allow_nan=False) + '\n').encode()
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent) as temp:
        temp.write(data)
        temp.flush()
        try:
            os.link(temp.name, path)
        except FileExistsError:
            if path.read_bytes() != data:
                raise ValueError(f"Frozen input differs: {path}")


def manifest(examples, profile):
    precision = profile == 'precision'
    layers = (0, 8) if precision else LAYERS
    rows = []
    for entry in examples:
        e = dict(entry)
        design = candidates(e['question_id'])
        if hashlib.sha256((ROOT/e['image_path']).read_bytes()).hexdigest() != e['image_sha256']:
            raise ValueError(f"Image hash mismatch for {e['image_id']}")
        # Only two possible condition lists per image, shared across layers.
        e.update(window_design=design, retained_sets=retained(design, 1, precision),
                 context_retained_sets=retained(design, 0, precision))
        rows.append(e)
    return dict(examples=rows, diagnostic_examples=[], seed=SEED, layers=layers,
                context_layers=CONTEXT_LAYERS, max_new_tokens=128, variants=True,
                variant_all_coalitions=True, strict_variant_probability=False,
                window_probe=profile=='pilot', validate_variant_subsets=precision,
                profile=profile)


def main():
    base = ROOT/'experiments/measurement_confirmation'
    pool = json.loads((base/'input500.json').read_text())
    old = json.loads((base/'input200.json').read_text())['examples']
    assert len(old)==200 and pool['examples'][:200]==old
    main_rows = pool['examples'][200:400]
    pilot_rows = random.Random(SEED).sample(old, 10)
    previously_seen = set(pool['excluded_images']) | {e['image_id'] for e in old}
    for directory in ('textvqa20','textvqa200'):
        subset = json.loads((ROOT/'experiments'/directory/'subset.json').read_text())
        previously_seen.update(e['image_id'] for e in subset['examples'])
    ids = {e['image_id'] for e in main_rows}
    assert len(ids)==200 and not ids.intersection(previously_seen)
    for name, rows, profile in [('pilot',pilot_rows,'pilot'),('precision',pilot_rows[:2],'precision')]:
        freeze(DESIGN/f'{name}.json', manifest(rows,profile))
    for start in range(0,200,10):
        freeze(DESIGN/f'main-{start//10:02}.json',manifest(main_rows[start:start+10],'main'))
    # Compact public commitment to the exact inputs; large runner manifests stay local.
    freeze(HERE/'cohorts.json', dict(
        parent_sha256=hashlib.sha256((base/'input500.json').read_bytes()).hexdigest(),
        pilot_image_ids=[e['image_id'] for e in pilot_rows],
        main_image_ids=[e['image_id'] for e in main_rows],
        manifests={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(DESIGN.glob('*.json'))}))
    print(f'Frozen 10 pilot and 200 fresh images in {DESIGN}')


if __name__=='__main__':
    main()
