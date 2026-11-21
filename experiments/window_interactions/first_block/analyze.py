"""Paired case study at the input and output of decoder block zero."""
import argparse
import csv
from collections import defaultdict
import json
import math
from pathlib import Path
from statistics import mean

from design_cases import HERE, MANIFEST, PARENT, STORE, FULL, digest, patches, read, subsets


def read_rows(folder, manifest, wanted, precision):
    config = read(folder/'config.json')
    audit = read(folder/'audit.json')
    assert config['manifest_sha256']==digest(manifest) and audit['status']=='passed'
    assert config['dtype']==precision and config['backend']==('eager' if precision=='fp32' else 'flash_attention_2')
    rows = {}
    with (folder/'conditions.jsonl').open() as stream:
        for line in stream:
            r=json.loads(line)
            k=r['question_id'],r['layer'],tuple(r['kept_visual_tokens'])
            if k not in wanted:
                continue
            assert k not in rows
            rows[k]=dict(score=round(r['textvqa_score'],10), mass=math.exp(r['variant_log_weighted_mass']),
                         text=r['generated_text'], ids=r['generated_token_ids'], truncated=r['generation_truncated'])
    return rows


def historical(keys, precision):
    result={}
    for line in (PARENT/'submissions.tsv').read_text().splitlines():
        name,job=line.split()
        subset={k for k in keys if k[1]==0}
        result.update(read_rows(PARENT/f'{name}-{job}'/precision,PARENT/(name+'.json'),subset,precision))
    assert set(result)=={k for k in keys if k[1]==0}
    if precision=='fp16':
        for line in (STORE/'main-submissions.tsv').read_text().splitlines():
            name,job=line.split()
            manifest=STORE/'design'/(name+'.json')
            questions={e['question_id'] for e in read(manifest)['examples']}
            subset={k for k in keys if k[0] in questions and k[1]==1}
            if subset:
                result.update(read_rows(STORE/f'{name}-{job}'/'results',manifest,subset,precision))
    return result


def measure(table, q, layer, ws):
    rows={s:table[q,layer,patches(s)] for s in subsets(ws)}
    joint=rows[tuple(ws)]
    empty=rows[()]
    proper=[r for s,r in rows.items() if len(s)<len(ws)]
    best=max(r['score'] for r in proper)
    improves=joint['score']>empty['score']
    return dict(score=joint['score'], empty_score=empty['score'], full_score=table[q,layer,FULL]['score'],
                text=joint['text'],empty_text=empty['text'],score_gain=joint['score']-empty['score'],
                best_proper_score=best,advantage_over_best=joint['score']-best,
                improves=improves, any_proper_improves=best>empty['score'],
                minimal=improves and best<=empty['score'],ceiling=empty['score']==1,
                mass=joint['mass'],empty_mass=empty['mass'],mass_gain=joint['mass']-empty['mass'],
                mass_excess=joint['mass']-empty['mass']-sum(rows[(w,)]['mass']-empty['mass'] for w in ws),
                truncated=any(r['truncated'] for r in rows.values()))


def paired_mean(rows, p, field):
    by_image=defaultdict(list)
    for r in rows:
        by_image[r['image']].append(tuple(r[p][k][field] for k in (0,1)))
    return [mean(mean(x[k] for x in items) for items in by_image.values()) for k in (0,1)]


def analyze(run):
    selection=read(HERE/'selection.json')
    assert digest(MANIFEST)==selection['manifest_sha256']
    m=read(MANIFEST)
    keys={(e['question_id'],layer,tuple(s)) for e in m['examples'] for layer in m['layers'] for s in e['retained_sets']}
    cases=[dict(question=c['question'],image=c['image'],windows=ws) for c in selection['cases'] for ws in c['minimum_sets']]
    overlaps={}
    for p in ('fp16','fp32'):
        table=read_rows(run/p,MANIFEST,keys,p)
        assert set(table)==keys
        old=historical(keys,p)
        for k in (0,1):
            common=[key for key in old if key[1]==k]
            n=selection['conditions_per_layer'] if k==0 else (selection['historical_fp16_layer1'] if p=='fp16' else 0)
            assert len(common)==n
            if common:
                overlaps[f'{p}_K{k}']=dict(count=n,score_changes=sum(table[t]['score']!=old[t]['score'] for t in common),
                        token_changes=sum(table[t]['ids']!=old[t]['ids'] for t in common),
                        max_mass_difference=max(abs(table[t]['mass']-old[t]['mass']) for t in common))
        for r in cases:
            r[p]=[measure(table,r['question'],k,r['windows']) for k in (0,1)]
    return cases,overlaps


def export(run):
    cases,overlaps=analyze(run)
    dest=run/'analysis'
    dest.mkdir(exist_ok=True)
    columns=['question','image','windows','profile','layer',*cases[0]['fp16'][0]]
    with (dest/'contrasts.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=columns)
        writer.writeheader()
        for r in cases:
            for p in ('fp16','fp32'):
                for k,row in enumerate(r[p]):
                    writer.writerow(dict(question=r['question'],image=r['image'],windows=','.join(map(str,r['windows'])),profile=p,layer=k,**row))
    summary=dict(job=run.name,overlap=overlaps,questions={},profiles={},robust={})
    for q in sorted({r['question'] for r in cases}):
        rr=[r for r in cases if r['question']==q]
        summary['questions'][q]=dict(size=len(rr[0]['windows']),sets=len(rr),
            robust=sum(all(r[p][1]['minimal'] for p in ('fp16','fp32')) for r in rr),
            gain_both=sum(all(r[p][1]['improves'] for p in ('fp16','fp32')) for r in rr),
            **{p:dict(empty=[row['empty_score'] for row in rr[0][p]],
                      empty_text=[row['empty_text'] for row in rr[0][p]],
                      minimal=sum(r[p][1]['minimal'] for r in rr),
                      improving=sum(r[p][1]['improves'] for r in rr),
                      proper_improves=sum(r[p][1]['any_proper_improves'] for r in rr))
               for p in ('fp16','fp32')})
    qs=summary['questions']
    summary['robust']=dict(images=sum(v['robust']>0 for v in qs.values()),sets=sum(v['robust'] for v in qs.values()))
    ceiling=sum(all(v[p]['empty'][1]==1 for p in ('fp16','fp32')) for v in qs.values())
    smaller=sum(all(r[p][1]['improves'] and r[p][1]['any_proper_improves'] for p in ('fp16','fp32')) for r in cases)
    for p in ('fp16','fp32'):
        summary['profiles'][p]=dict(k0_minimal=sum(r[p][0]['minimal'] for r in cases),
            k1_minimal=sum(r[p][1]['minimal'] for r in cases),k1_improving=sum(r[p][1]['improves'] for r in cases),
            k1_empty_ceiling_images=sum(v[p]['empty'][1]==1 for v in qs.values()),
            **{f:paired_mean(cases,p,f) for f in ('score','empty_score','score_gain','advantage_over_best','mass_gain','mass_excess')})
    (dest/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    lines=['# Combinazioni minime ai due lati del primo blocco','',
           f"Al layer 1, {summary['robust']['sets']}/22 combinazioni su {summary['robust']['images']}/7 immagini migliorano "
           "lo score del vuoto senza che alcun sottoinsieme proprio lo migliori, in entrambi i profili per gli stessi ID.",
           '', '| Domanda | Finestre | Combinazioni | Minime K1 in entrambi | Migliorative K1 in entrambi | Score vuoto FP32 K0 → K1 |',
           '|---:|---:|---:|---:|---:|---:|']
    for q,v in qs.items():
        a,b=v['fp32']['empty']
        lines.append(f"| {q} | {v['size']} | {v['sets']} | {v['robust']} | {v['gain_both']} | {a:g} → {b:g} |")
    lines+=['','| Profilo | Minime K0 → K1 (su 22) | Guadagno medio sul vuoto, score (pp) | Guadagno medio sul vuoto, massa (pp) | Immagini con vuoto a credito pieno a K1 |',
            '|---|---:|---:|---:|---:|']
    for p,v in summary['profiles'].items():
        s,t=v['score_gain']; a,b=v['mass_gain']
        lines.append(f"| {p} | {v['k0_minimal']} → {v['k1_minimal']} | {100*s:.2f} → {100*t:.2f} | {100*a:.2f} → {100*b:.2f} | {v['k1_empty_ceiling_images']}/7 |")
    lines+=['', '| Profilo | Score medio del gruppo K0 → K1 (%) | Score medio del vuoto (%) | Eccesso sulla somma dei guadagni dei singoli, massa (pp) |',
            '|---|---:|---:|---:|']
    for p,v in summary['profiles'].items():
        pairs=[' → '.join(f'{100*x:.2f}' for x in v[key]) for key in ('score','empty_score','mass_excess')]
        lines.append('| '+' | '.join([p,*pairs])+' |')
    lines+=['', f"In {ceiling}/7 immagini il controllo vuoto al layer 1 ottiene già credito pieno in entrambi i profili. "
            f"In {smaller}/22 combinazioni il gruppo continua a migliorare lo score in entrambi i profili e lo migliora anche almeno un suo sottoinsieme proprio in ciascun profilo.",
            '', 'Le medie pesano allo stesso modo le sette immagini. Le combinazioni sono state selezionate in base alle risposte al layer 0. '
            'I confronti descrivono questi casi. Il controllo vuoto al layer 1 include gli effetti del primo blocco con immagine intera.',
            '', '[Contrasti per combinazione](contrasts.csv) · [Audit della sovrapposizione e statistiche per immagine](summary.json)']
    (dest/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('run',type=Path)
    export(parser.parse_args().run)
