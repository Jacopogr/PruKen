"""Post-confirmation exploratory decompositions using existing token probabilities."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import sys
import numpy as np
from variants import logsumexp

ROOT=Path(__file__).resolve().parents[2]
ORDER={'uniform':0,'diverse':1,'question_top':2}
NAMES=['first_probability','canonical_mean_no_eos','canonical_sum_no_eos','canonical_eos',
       'canonical_case_eos','normalized_aliases_eos','normalized_aliases_case_eos',
       'all_variants_eos','all_variants_weighted_eos']


def metric_values(row,example,normalize):
    variants=row['answer_variants'];canonical=tuple(example['reference_token_ids']+[2])
    ref=next(v for v in variants if tuple(v['token_ids'])==canonical)
    target=example['target_answer'];cap=target[:1].upper()+target[1:]
    norm={normalize(s) for s in example['reference_answers']};norm.discard('')
    normcap=norm|{s[:1].upper()+s[1:] for s in norm}
    def mass(strings):
        selected=[sum(v['logps']) for v in variants if set(v['aliases']) & strings]
        assert selected
        return logsumexp(selected)
    # The same saved EOS-pass token probabilities are used for EOS/no-EOS
    # controls, avoiding a pass-shape arithmetic confound in that contrast.
    return dict(first_probability=row['first_probability'],
        canonical_mean_no_eos=sum(ref['logps'][:-1])/len(ref['logps'][:-1]),
        canonical_sum_no_eos=sum(ref['logps'][:-1]),canonical_eos=sum(ref['logps']),
        canonical_case_eos=mass({target,cap}),normalized_aliases_eos=mass(norm),
        normalized_aliases_case_eos=mass(normcap),
        all_variants_eos=logsumexp([sum(v['logps']) for v in variants]),
        all_variants_weighted_eos=logsumexp([sum(v['logps'])+math.log(v['textvqa_weight']) for v in variants]))


def main():
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    spec=importlib.util.spec_from_file_location('official',ROOT/'third_party/information-horizon/llava/eval/m4c_evaluator.py')
    official=importlib.util.module_from_spec(spec);spec.loader.exec_module(official);normalize=official.EvalAIAnswerProcessor()
    m=json.loads((a.run/'manifest.json').read_text());lookup={}
    for line in (a.run/'results/conditions.jsonl').open():
        r=json.loads(line)
        if len(r['kept_visual_tokens'])==4:lookup[r['question_id'],r['layer'],tuple(r['kept_visual_tokens'])]=r
    weights=np.random.default_rng(2026111704).multinomial(200,np.full(200,1/200),size=10000)/200
    summaries=[];contrasts=[];selections=[]
    for layer in m['layers']:
        scores={name:[] for name in NAMES}
        for e in m['examples']:
            groups=sorted(e['groups'],key=lambda g:(ORDER[g['kind']],g['repeat']))
            rows=[lookup[e['question_id'],layer,tuple(g['tokens'])] for g in groups]
            values=[metric_values(r,e,normalize) for r in rows]
            for name in NAMES:
                index=max(range(6),key=lambda i:values[i][name]);r=rows[index]
                scores[name].append(r['textvqa_score'])
                selections.append(dict(question_id=e['question_id'],layer=layer,metric=name,
                    tokens=groups[index]['tokens'],generated_text=r['generated_text'],score=r['textvqa_score']))
        for name in NAMES:
            delta=np.array(scores[name])-scores[NAMES[0]];lo,hi=np.quantile(weights@delta,[.025,.975])
            summaries.append(dict(layer=layer,metric=name,mean_score=float(np.mean(scores[name])),
                gain_over_first=float(delta.mean()),ci95=[float(lo),float(hi)]))
        for left,right,meaning in [('canonical_sum_no_eos','canonical_eos','EOS termination'),
            ('canonical_eos','canonical_case_eos','Capitalization of canonical reference'),
            ('canonical_eos','normalized_aliases_eos','Normalized annotation aliases'),
            ('normalized_aliases_eos','normalized_aliases_case_eos','Capitalization with aliases'),
            ('canonical_case_eos','normalized_aliases_case_eos','Aliases with capitalization'),
            ('normalized_aliases_case_eos','all_variants_eos','Additional original annotation spellings'),
            ('all_variants_eos','all_variants_weighted_eos','Official score weights')]:
            delta=np.array(scores[right])-scores[left];lo,hi=np.quantile(weights@delta,[.025,.975])
            contrasts.append(dict(layer=layer,left=left,right=right,meaning=meaning,gain=float(delta.mean()),
                ci95=[float(lo),float(hi)],improved=int((delta>0).sum()),worse=int((delta<0).sum())))
    a.output.mkdir(parents=True,exist_ok=True)
    result=dict(note='Post-run exploratory within-image metric ablations on the same 200 confirmation images; pointwise intervals, no independent confirmation or causal attribution. All likelihood variants are annotation-derived; EOS and no-EOS controls share the saved EOS forward pass.',
        summaries=summaries,paired_contrasts=contrasts)
    (a.output/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.output/'selections.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in selections))
    print(json.dumps([r for r in contrasts if r['layer']==0],indent=2))


if __name__=='__main__':main()
