"""Restore exact official OCR prompts, reusing the completed no-OCR candidates."""
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'experiments/group_interactions'))
from protocol import expected_prompt


def restore(base, official_rows):
    assert base['ocr'] is False
    result = copy.deepcopy(base)
    result['ocr'] = True
    result['note'] = 'Matched OCR counterpart: same examples, targets, candidates, layers and thresholds; only source OCR prompt restored.'
    for before, after in zip(base['examples'], result['examples']):
        assert before['prompt'] == expected_prompt(before, False)
        row = official_rows[before['source_index']]
        assert row['question_id'] == before['image_id']
        assert row['text'] == before['source_prompt_with_ocr']
        after['prompt'] = row['text']
        assert after['prompt'] == expected_prompt(after, True)
        assert {k:v for k,v in before.items() if k!='prompt'} == {k:v for k,v in after.items() if k!='prompt'}
    return result


def main():
    source = ROOT/'experiments/representation_groups/selected_manifest.json'
    cfg = json.loads((ROOT/'experiments/representation_groups/run_config.json').read_text())
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == cfg['manifest_sha256']
    questions = ROOT/'artifacts/questions.jsonl'
    question_hash = hashlib.sha256(questions.read_bytes()).hexdigest()
    assert question_hash == json.loads((ROOT/'experiments/textvqa200/subset.json').read_text())['source_sha256']
    rows = [json.loads(x) for x in questions.read_text().splitlines()]
    manifest = restore(json.loads(source.read_text()), rows)
    manifest['paired_noocr'] = dict(job='530920.hpc3-head1.unitn.it',
        source_manifest=str(source.relative_to(ROOT)), source_manifest_sha256=digest,
        question_source_sha256=question_hash, selection_reused=True,
        selection_timing_note='Selection timings belong to the previous no-OCR run; candidates are not recomputed in the OCR run.')
    target = Path(__file__).with_name('manifest.json')
    if target.exists():
        assert json.loads(target.read_text()) == manifest, 'Refusing to overwrite a changed manifest'
    target.write_text(json.dumps(manifest, indent=2)+'\n')
    print('Verified 200 exact official OCR prompts; all candidate IDs/targets/layers unchanged.')


if __name__ == '__main__':
    main()
