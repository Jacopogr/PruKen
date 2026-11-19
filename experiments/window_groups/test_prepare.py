from pathlib import Path

from prepare import build_manifest

ROOT = Path(__file__).resolve().parents[2]


def test_manifest():
    m = build_manifest(ROOT)
    assert m['count'] == len(m['examples']) == 204
    assert len({e['question_id'] for e in m['examples']}) == 204
    assert all(e['reference_ids'] for e in m['examples'])
    assert sum(e['starts_with_space_piece'] for e in m['examples']) == 37
    assert all(len(e['image_sha256']) == 64 for e in m['examples'])
    assert m['layers'] == [0, 1, 2, 4, 8] and m['sizes'] == [2, 4, 8]
    assert m['images_dir'] == 'artifacts/textvqa400/images'
