"""Audit a completed intervention run using only the standard library."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def verify(directory, manifest_path):
    cfg=json.loads((directory/'config.json').read_text())
    manifest=json.loads(manifest_path.read_text())
    assert cfg['manifest_sha256']==hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    complete=json.loads((directory/'complete.json').read_text())
    assert complete['status']=='passed'
    conditions=[json.loads(x) for x in (directory/'conditions.jsonl').read_text().splitlines()]
    pairs=[json.loads(x) for x in (directory/'pairs.jsonl').read_text().splitlines()]
    examples=manifest['examples'][:5] if cfg['mode']=='probe' else manifest['examples']
    expected_layers=[0,24] if cfg['mode']=='probe' else manifest['layers']
    assert complete['examples']==len(examples) and complete['layers']==expected_layers
    count=0; n_pairs=0
    all_keys=set()
    for e in examples:
      for k in expected_layers:
        rows=[x for x in conditions if x['question_id']==e['question_id'] and x['layer']==k]
        ps=e['pairs'] if cfg['mode']=='explore' else [x for kind in ['adjacent','separated'] for x in [p for p in e['pairs'] if p['kind']==kind][:2]]
        expected=[(),tuple(range(576))]+[(i,) for i in sorted({i for p in ps for i in p['tokens']})]+[tuple(p['tokens']) for p in ps]
        lookup={tuple(x['kept_visual_tokens']):x for x in rows}
        assert len(rows)==len(lookup)==len(expected) and set(lookup)==set(expected)
        count+=len(rows)
        empty_length=lookup[()]['sequence_length']
        targets=set()
        for tokens,r in lookup.items():
            all_keys.add((e['question_id'],k,tokens))
            assert r['sequence_length']==empty_length+len(tokens) and r['visual_offset']==35
            assert r['image_id']==e['image_id'] and r['target_answer']==e['target_answer']
            assert r['rendered_prompt'].endswith(e['prompt']+' ASSISTANT:')
            assert 0<=r['probability']<=1 and math.isfinite(r['log_probability'])
            assert math.isclose(math.exp(r['log_probability']),r['probability'],rel_tol=1e-5,abs_tol=1e-10)
            assert r['seconds']>0 and r['peak_allocated_bytes']>0
            targets.add(r['target_token_id'])
        assert len(targets)==1
        actual=[x for x in pairs if x['question_id']==e['question_id'] and x['layer']==k]
        assert len(actual)==len(ps)
        assert [(x['tokens'],x['kind']) for x in actual]==[(x['tokens'],x['kind']) for x in ps]
        for r in actual:
            i,j=r['tokens']; f0=lookup[()]['probability']; fi=lookup[(i,)]['probability'];fj=lookup[(j,)]['probability'];fij=lookup[(i,j)]['probability']
            for key,value in dict(isolated_i=fi-f0,isolated_j=fj-f0,joint_gain=fij-f0,interaction=fij-fi-fj+f0).items():
                assert math.isclose(r[key],value,abs_tol=1e-12),key
            logj=lookup[(i,j)]['log_probability']-lookup[(i,)]['log_probability']-lookup[(j,)]['log_probability']+lookup[()]['log_probability']
            assert math.isclose(r['log_probability_interaction'],logj,abs_tol=1e-12)
            assert r['full_probability']==lookup[tuple(range(576))]['probability']
            t=manifest['thresholds']
            assert r['low_isolated_high_joint']==(abs(fi-f0)<t['singleton_abs'] and abs(fj-f0)<t['singleton_abs'] and fij-f0>t['joint_gain'] and fij-fi-fj+f0>t['interaction'])
        n_pairs+=len(actual)
    assert count==len(conditions)==len(all_keys)==complete['conditions']
    assert n_pairs==len(pairs)==complete['pairs']
    validations=json.loads((directory/'validations.json').read_text())
    assert len(validations)==len(examples)*len(expected_layers)==complete['validated_full_suffixes']
    assert {(v['question_id'],v['layer']) for v in validations}=={(e['question_id'],k) for e in examples for k in expected_layers}
    for v in validations:
        assert len(v['checks'])==(3 if cfg['mode']=='probe' else 1)
        for check in v['checks']:
            assert check['max_abs_logit_error']<=cfg['tolerances']['logits_max_abs']
            assert check['target_probability_error']<=cfg['tolerances']['target_probability_abs']
    report=dict(status='passed',conditions=count,pairs=n_pairs,questions=len(examples),layers=expected_layers,
                note='Manifest, completeness, targets, positions, probability/log-probability, interaction arithmetic and validation coverage checked; no GPU recomputation.')
    (directory/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('results',type=Path)
    p.add_argument('--manifest',type=Path,default=Path(__file__).with_name('manifest.json'))
    a=p.parse_args(); print(json.dumps(verify(a.results,a.manifest),indent=2))
