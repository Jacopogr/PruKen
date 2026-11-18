"""Compare backend, arithmetic, ranks and greedy outputs without pooling cohorts."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it'
PROFILES=['fp16-flash','fp16-eager','fp32-eager']
METRICS=['first_probability','variant_log_weighted_mass']
ORDER={'uniform':0,'diverse':1,'question_top':2}


def main():
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);a=p.parse_args()
    manifest_path=a.run/'manifest.json';m=json.loads(manifest_path.read_text())
    digest=hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    rows={};configs={};summaries=[];contrasts=[]
    def load(path):
        return {(r['question_id'],r['layer'],tuple(r['kept_visual_tokens'])):r for r in
                (json.loads(s) for s in path.read_text().splitlines()) if len(r['kept_visual_tokens']) in [0,4,576]}
    rows['original']=load(OLD/'results/conditions.jsonl')
    for profile in PROFILES:
        path=a.run/profile
        assert json.loads((path/'audit.json').read_text())['status']=='passed'
        cfg=json.loads((path/'config.json').read_text());assert cfg['manifest_sha256']==digest
        assert cfg['layers']==[0,24];configs[profile]=cfg;rows[profile]=load(path/'conditions.jsonl')
    ids=[e['question_id'] for e in m['examples']];byid={e['question_id']:e for e in m['examples']}
    selected={};per_image=[]
    for profile in ['original']+PROFILES:
        for layer in m['layers']:
            for q in ids:
                groups=sorted(byid[q]['groups'],key=lambda g:(ORDER[g['kind']],g['repeat']))
                keys=[(q,layer,tuple(sorted(g['tokens']))) for g in groups]
                for metric in METRICS:
                    key=max(keys,key=lambda key:rows[profile][key][metric]);r=rows[profile][key]
                    selected[profile,layer,q,metric]=key
                    per_image.append(dict(profile=profile,layer=layer,question_id=q,metric=metric,
                        tokens=list(key[2]),generated_text=r['generated_text'],score=r['textvqa_score'],
                        value=r[metric],random20=q in m['robustness']['random20'],diagnostic13=q in m['robustness']['diagnostic13']))
    for scope in ['random20','diagnostic13']:
        qs=m['robustness'][scope];assert len(qs)==(20 if scope=='random20' else 13)
        for layer in m['layers']:
            for profile in ['original']+PROFILES:
                first=[rows[profile][selected[profile,layer,q,METRICS[0]]]['textvqa_score'] for q in qs]
                weighted=[rows[profile][selected[profile,layer,q,METRICS[1]]]['textvqa_score'] for q in qs]
                d=np.array(weighted)-first
                # Fixed original generated scores isolate changes in the ranks;
                # regenerated profile scores above include both rank and decoding.
                rank_only=[rows['original'][selected[profile,layer,q,METRICS[1]]]['textvqa_score']-
                           rows['original'][selected[profile,layer,q,METRICS[0]]]['textvqa_score'] for q in qs]
                summaries.append(dict(scope=scope,images=len(qs),layer=layer,profile=profile,
                    first_score=float(np.mean(first)),weighted_score=float(np.mean(weighted)),
                    mean_difference=float(d.mean()),improved=int((d>0).sum()),same=int((d==0).sum()),worse=int((d<0).sum()),
                    frozen_original_answers_rank_only_gain=float(np.mean(rank_only))))
            for left,right in [('original','fp16-flash'),('fp16-flash','fp16-eager'),('fp16-eager','fp32-eager')]:
                keys=[key for key in rows[right] if key[0] in qs and key[1]==layer]
                quartet_keys=[key for key in keys if len(key[2])==4]
                contrasts.append(dict(scope=scope,layer=layer,left=left,right=right,conditions=len(keys),
                    max_abs_first_difference=max(abs(rows[right][k]['first_probability']-rows[left][k]['first_probability']) for k in keys),
                    max_abs_weighted_logmass_difference=max(abs(rows[right][k]['variant_log_weighted_mass']-rows[left][k]['variant_log_weighted_mass']) for k in keys),
                    selected_group_changes={metric:sum(selected[left,layer,q,metric]!=selected[right,layer,q,metric] for q in qs) for metric in METRICS},
                    quartet_answer_token_changes=sum(rows[left][k]['generated_token_ids']!=rows[right][k]['generated_token_ids'] for k in quartet_keys),
                    quartet_score_changes=sum(rows[left][k]['textvqa_score']!=rows[right][k]['textvqa_score'] for k in quartet_keys)))
    report=dict(status='passed',manifest_sha256=digest,summaries=summaries,contrasts=contrasts,
        configs=configs,note='Post-confirmation numerical check. Random20 selected by IDs alone; diagnostic13 selected from known score improvements and reported separately. No pooled estimate, no new 200-image confirmatory claim. FP32 casts already loaded weights. Rank-only evaluation fixes original decoded scores; regenerated evaluation changes both ranks and decoding.')
    (a.run/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    (a.run/'selections.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in per_image))
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
