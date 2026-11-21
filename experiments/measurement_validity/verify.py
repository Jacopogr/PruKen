"""Independent CPU completeness, sequence arithmetic and official scoring audit."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
from protocol import retained_conditions,KINDS

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'third_party/information-horizon'))


def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=Path)
    p.add_argument('--manifest',type=Path,default=Path(__file__).with_name('manifest.json'));a=p.parse_args()
    from llava.eval.m4c_evaluator import TextVQAAccuracyEvaluator
    # Importing via llava can initialize model classes, but does not load weights or use a GPU.
    evaluator=TextVQAAccuracyEvaluator()
    path=a.manifest;m=json.loads(path.read_text())
    if m.get('variants'):
        sys.path.insert(0,str(ROOT/'experiments/measurement_confirmation'))
        from variants import summarize
    cfg=json.loads((a.results/'config.json').read_text());done=json.loads((a.results/'complete.json').read_text())
    assert done['status']=='passed' and cfg['manifest_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
    lookup={e['question_id']:e for e in m['examples']+m['diagnostic_examples']}
    expected={};byunit={}
    for qid in cfg['question_ids']:
        e=lookup[qid];groups=e['groups']
        if cfg['mode']=='probe':groups=[next(g for g in groups if g['kind']==k) for k in KINDS]
        if cfg['mode']=='precision':groups=[next(g for g in groups if g['kind']=='question_top')]
        for layer in cfg['layers']:
            sets=retained_conditions(e,m,groups,layer)
            expected[qid,layer]=set(sets);byunit[qid,layer]=set()
    count=0;truncated=0
    with (a.results/'conditions.jsonl').open() as stream:
      for line in stream:
        r=json.loads(line);e=lookup[r['question_id']];unit=r['question_id'],r['layer'];tokens=tuple(r['kept_visual_tokens'])
        assert tokens in expected[unit] and tokens not in byunit[unit];byunit[unit].add(tokens)
        assert r['reference_token_ids']==e['reference_token_ids'] and r['target_answer']==e['target_answer']
        assert r['diagnostic_only']==e['diagnostic_only'] and r['initial_boundary']==e['initial_boundary']
        assert r['image_id']==e['image_id'] and r['visual_offset']==35
        assert r['rendered_prompt'].endswith(e['prompt']+' ASSISTANT:')
        lp=r['reference_logps'];T=len(e['reference_token_ids']);assert len(lp)==T
        assert all(math.isfinite(v) and v<=0 for v in lp)
        assert math.isclose(r['reference_log_probability'],sum(lp),abs_tol=1e-9)
        assert math.isclose(r['mean_reference_log_probability'],sum(lp)/T,abs_tol=1e-9)
        assert math.isclose(r['first_probability'],math.exp(r['primary_log_probability']),abs_tol=1e-10)
        assert math.isclose(r['teacher_first_probability'],math.exp(lp[0]),abs_tol=1e-10)
        assert math.isclose(r['teacher_forced_mean_probability'],sum(map(math.exp,lp))/T,abs_tol=1e-9)
        content=[v for v,t in zip(lp,e['reference_token_ids']) if t!=29871]
        assert r['mean_nonboundary_log_probability']==(sum(content)/len(content) if content else None)
        free=r['free_running_reference_logps'];assert len(free)<=T
        assert r['free_running_reference_coverage']==len(free)/T
        if cfg['mode']!='precision':
            assert len(free)==min(T,len(r['generated_token_ids']))
            assert 1<=len(r['generated_token_ids'])<=cfg['max_new_tokens']
            assert math.isclose(r['free_running_reference_mean_probability'],sum(map(math.exp,free))/len(free),abs_tol=1e-9)
            score=evaluator.eval_pred_list([dict(pred_answer=r['generated_text'],gt_answers=e['reference_answers'])])
            assert score==r['textvqa_score']
            assert math.isclose(r['first_prefill_vs_teacher_probability_error'],abs(r['first_probability']-r['teacher_first_probability']),abs_tol=1e-10)
            truncated+=r['generation_truncated']
        else:assert r['generated_text'] is None and r['textvqa_score'] is None
        assert r['teacher_seconds']>=0 and r['generation_seconds']>=0
        if m.get('variants'):
            variants=r['answer_variants']
            measured=m.get('variant_all_coalitions',False) or len(tokens) in [0,4,576]
            assert len(variants)==(len(e['answer_variants']) if measured else 0)
            assert r['variant_seconds']>=0
            for saved,frozen in zip(variants,e['answer_variants']):
                assert {k:saved[k] for k in frozen}==frozen
                assert len(saved['logps'])==len(saved['token_ids'])
                assert saved['token_ids'][-1]==2 and 2 not in saved['token_ids'][:-1]
                assert all(math.isfinite(v) and v<=0 for v in saved['logps'])
                weight=evaluator.eval_pred_list([dict(pred_answer=saved['text'],gt_answers=e['reference_answers'])])
                assert weight==saved['textvqa_weight']
            if variants:
                for k,v in summarize(variants).items():assert math.isclose(v,r[k],abs_tol=1e-9)
        count+=1
    assert byunit==expected and count==done['conditions']
    v=json.loads((a.results/'validations.json').read_text())
    assert {(x['question_id'],x['layer']) for x in v}==set(expected)
    for x in v:
        assert x['checks']
        for c in x['checks']:
            assert c['max_abs_logit_error']<=cfg['tolerances']['max_abs_logit']
            if c['strict_probability']:assert c['max_abs_target_probability_error']<=cfg['tolerances']['max_abs_target_probability']
    warnings=sum(not c['probability_within_tolerance'] for x in v for c in x['checks'])
    report=dict(status='passed',conditions=count,units=len(expected),generation_truncated=truncated,
        numerical_probability_warnings=warnings,
        note='All coalitions, frozen targets/prompts, log/probability arithmetic, free-prefix coverage, official TextVQA per-condition scores and numerical checks verified; no GPU inference repeated.')
    (a.results/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
