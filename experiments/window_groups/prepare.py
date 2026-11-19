"""Build the window-group manifest from the TextVQA-400 score-1 examples (CPU only)."""
import argparse
import hashlib
import json
from pathlib import Path

import protocol as P

ROOT = Path(__file__).resolve().parents[2]
SOURCE = 'experiments/textvqa400/results/2026-11-18/score1_examples.json'
SUBSET = 'experiments/textvqa400/subset.json'
MANIFEST = Path(__file__).with_name('manifest.json')


def build_manifest(root):
    source = root/SOURCE
    examples = json.loads(source.read_text())
    subset = json.loads((root/SUBSET).read_text())
    images = {x['question_id']: x for x in subset['examples']}
    entries = []
    for e in examples:
        assert e['score'] >= 1-1e-9 and e['reference_ids'], e['question_id']
        image = images[e['question_id']]
        assert image['image_id'] == e['image_id']
        entries.append(dict(question_id=e['question_id'], image_id=e['image_id'],
            image_sha256=image['image_sha256'], prompt=e['prompt'], rendered_prompt=e['rendered_prompt'],
            answer=e['answer'], reference_ids=e['reference_ids'],
            starts_with_space_piece=e['reference_ids'][0] == P.SPACE_PIECE))
    return dict(source=SOURCE, source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        subset_sha256=subset['subset_sha256'], images_dir='artifacts/textvqa400/images',
        selection='full-model official TextVQA score 1 on the TextVQA-400 sample; reference = generated ids',
        prompt='original OCR prompt (as in the paper and the TextVQA-400 run), vicuna_v1',
        seed=P.SEED, layers=P.LAYERS, sizes=P.SIZES, context_size=P.CONTEXT_SIZE,
        random_draws=P.RANDOM_DRAWS, criteria=P.CRITERIA, start_labels=P.START_LABELS,
        max_padding=P.MAX_PADDING,
        position_policy='original RoPE positions of kept tokens; all text states kept at the boundary',
        count=len(entries), examples=entries)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--force', action='store_true', help='replace a different existing manifest')
    args = parser.parse_args()
    manifest = build_manifest(ROOT)
    if MANIFEST.exists() and not args.force:
        assert json.loads(MANIFEST.read_text()) == manifest, 'Different manifest exists; use --force'
    MANIFEST.write_text(json.dumps(manifest, indent=1)+'\n')
    print(f'{manifest["count"]} examples, {sum(e["starts_with_space_piece"] for e in manifest["examples"])} '
          f'start with the bare space piece')


if __name__ == '__main__':
    main()
