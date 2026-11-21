"""Reduce both complete powersets, checking historical overlap and retaining all tied minima."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path

from prepare_cases import HERE, OUT, digest, patches, read, subsets


def minimum(rows, qualifies):
    eligible = [ws for ws in rows if qualifies(rows[ws]['score'])]
    if not eligible:
        return None, []
    n = min(map(len, eligible))
    return n, [list(ws) for ws in eligible if len(ws) == n]


def characterize(rows, windows):
    empty = rows[()]
    eight = rows[tuple(sorted(windows))]
    improved, winners = minimum(rows, lambda score: score > empty['score'])
    matched, matches = (minimum(rows, lambda score: score >= eight['score'])
                        if eight['score'] > empty['score'] else (None, []))
    singles = [rows[(w,)]['score'] for w in windows]
    return dict(empty=empty, eight=eight, max_single=max(singles),
                event=eight['score'] > empty['score'] and max(singles) <= empty['score'],
                min_improve=improved, improve_sets=winners, min_match=matched, match_sets=matches,
                witnesses=[dict(windows=ws, **rows[tuple(ws)]) for ws in matches[:1]],
                truncated=sum(r['truncated'] for r in rows.values()))


def collect(runs):
    selection = read(HERE/'selection.json')
    assert digest(OUT/'overlap.json') == selection['overlap_sha256']
    historical = {(r['question_id'],tuple(r['kept_visual_tokens'])):r for r in read(OUT/'overlap.json')}
    profiles = {p:{} for p in ('fp16','fp32')}
    checks = dict(rows=0, token_differences=0, score_differences=0, max_mass_difference=0.)
    jobs = {}
    for name, job in runs:
        assert name not in jobs
        jobs[name] = job
        path = OUT/(name+'.json')
        assert digest(path) == selection['shards'][name]
        examples = read(path)['examples']
        expected = {(e['question_id'],tuple(s)) for e in examples for s in e['retained_sets']}
        for p, table in profiles.items():
            source = OUT/f'{name}-{job}'/p
            cfg = read(source/'config.json')
            assert cfg['manifest_sha256']==digest(path) and cfg['pbs_job']==job
            assert (cfg['dtype'], cfg['backend'], cfg['layers']) == (p, 'eager' if p=='fp32' else 'flash_attention_2', [0])
            audit = read(source/'audit.json')
            assert audit['status']=='passed' and audit['conditions']==len(expected)
            seen = set()
            with (source/'conditions.jsonl').open() as stream:
                for line in stream:
                    r = json.loads(line)
                    key = r['question_id'],tuple(r['kept_visual_tokens'])
                    assert r['layer']==0 and key not in table
                    seen.add(key)
                    # The official leave-one-annotator-out average can differ by 1 ulp.
                    value = round(r['textvqa_score'], 10)
                    mass = math.exp(r['variant_log_weighted_mass'])
                    table[key] = dict(text=r['generated_text'],score=value,mass=mass,truncated=r['generation_truncated'])
                    if p=='fp16' and key in historical:
                        old = historical[key]
                        checks['rows'] += 1
                        checks['token_differences'] += old['generated_token_ids'] != r['generated_token_ids']
                        checks['score_differences'] += round(old['textvqa_score'],10) != value
                        checks['max_mass_difference'] = max(checks['max_mass_difference'],
                                                            abs(mass-math.exp(old['variant_log_weighted_mass'])))
            assert seen == expected
    assert jobs.keys() == selection['shards'].keys()
    assert checks['rows'] == len(historical)
    assert profiles['fp16'].keys() == profiles['fp32'].keys()
    cases = []
    for g in selection['groups']:
        case = dict(g)
        for p, table in profiles.items():
            case[p] = characterize({s:table[g['question'],patches(s)] for s in subsets(g['windows'])},g['windows'])
        cases.append(case)
    return dict(jobs=jobs, conditions_per_profile=len(profiles['fp16']),overlap=checks,cases=cases)


def distribution(cases, profile, metric):
    counts = Counter(r[profile][metric] for r in cases)
    return ', '.join(f'{k} → {n}' for k,n in sorted(counts.items(),key=lambda item:item[0] or 0))


def export(result, output):
    output.mkdir(parents=True,exist_ok=True)
    (output/'minima.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    cases = result['cases']
    columns = ['question','repeat','profile','event','empty_score','eight_score','min_improve','min_match',
               'n_min_improve','n_min_match']
    with (output/'cases.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=columns)
        w.writeheader()
        for c in cases:
            for p in ('fp16','fp32'):
                r=c[p]
                w.writerow(dict(question=c['question'],repeat=c['repeat'],profile=p,event=r['event'],
                                empty_score=r['empty']['score'],eight_score=r['eight']['score'],
                                min_improve=r['min_improve'],min_match=r['min_match'],
                                n_min_improve=len(r['improve_sets']),n_min_match=len(r['match_sets'])))
    checks=result['overlap']
    lines=['# Quante finestre bastano per migliorare la risposta?',
           '', 'Abbiamo testato tutti i 256 sottoinsiemi dei 15 gruppi selezionati su 14 immagini TextVQA. '
           'Ogni finestra contiene quattro patch. Il confronto riguarda le sole finestre del gruppo, '
           'con intervento prima del primo blocco e OCR nel prompt.',
           '', f"I due profili hanno ciascuno {result['conditions_per_profile']} condizioni distinte, "
           f"compresi 14 controlli con l’immagine intera. Nel confronto FP16 con lo studio precedente, "
           f"{checks['score_differences']} su {checks['rows']} controlli condivisi cambiano score e "
           f"{checks['token_differences']} cambiano sequenza generata. Lo scarto massimo di massa pesata "
           f"è {100*checks['max_mass_difference']:.5f} punti percentuali.",
           '', '| Profilo | Eventi riprodotti su 15 | Minimo per migliorare (finestre → gruppi) | Minimo per raggiungere lo score delle otto (finestre → gruppi) |',
           '|---|---:|---|---|']
    for p in ('fp16','fp32'):
        lines.append(f"| {p.upper()} | {sum(r[p]['event'] for r in cases)} | {distribution(cases,p,'min_improve')} | {distribution(cases,p,'min_match')} |")
    stable = [c for c in cases if c['fp16']['event'] and c['fp32']['event']]
    pairs = [c for c in stable if all(c[p]['min_improve']==2 for p in ('fp16','fp32'))]
    larger = [c for c in stable if all(c[p]['min_improve']>=3 for p in ('fp16','fp32'))]
    def shared(c, field):
        return sorted(set(map(tuple,c['fp16'][field])) & set(map(tuple,c['fp32'][field])))
    common_pairs = sum(bool(shared(c,'improve_sets')) for c in pairs)
    lines += ['', f"In {len(pairs)} gruppi su 15 una coppia basta a migliorare lo score in entrambi i profili. "
              f"In {common_pairs} di questi gruppi funziona almeno una stessa coppia. "
              f"In {len(larger)} gruppi su {len({c['image'] for c in larger})} immagini, entrambi i profili "
              "richiedono almeno tre finestre per ottenere qualsiasi miglioramento.",
              '', '| Domanda | Gruppo (0/1) | Minimo per migliorare FP16 / FP32 | Minimo per raggiungere le otto FP16 / FP32 |',
              '|---:|---:|---:|---:|']
    for c in cases:
        def show(field):
            return ' / '.join(str(c[p][field]) if c[p][field] is not None else '—' for p in ('fp16','fp32'))
        lines.append(f"| {c['question']} | {c['repeat']} | {show('min_improve')} | {show('min_match')} |")
    examples = sorted(stable, key=lambda c:(-c['fp16']['min_improve'],c['question'],c['repeat']))
    if examples:
        illustrated = [examples[0]]
        if len(examples)>1:
            illustrated.append(examples[-1])
        lines.extend(['','## Due casi osservati',''])
        for c in illustrated:
            r=c['fp16']
            witness = r['witnesses'][0]
            lines += [f"- Domanda {c['question']}, gruppo {c['repeat']} (FP16). Il vuoto genera "
                      f"«{r['empty']['text']}» (score {r['empty']['score']:g}). Le otto finestre generano "
                      f"«{r['eight']['text']}» ({r['eight']['score']:g}). Il sottoinsieme minimo "
                      f"{witness['windows']} raggiunge lo stesso credito o più con «{witness['text']}» "
                      f"({witness['score']:g})."]
    lines += ['', 'Un evento richiede che le otto finestre migliorino lo score rispetto al controllo vuoto e '
              'che nessuna finestra singola lo migliori. Il minimo per raggiungere lo score delle otto '
              'è definito quando le otto migliorano sul vuoto. Ogni profilo usa i propri controlli. '
              'La selezione dei casi in FP16 impedisce di stimare da questi 15 gruppi la frequenza sulla popolazione.',
              '', '## Decisione da discutere', '']
    if larger:
        lines += [f"Nei {len(larger)} casi che richiedono almeno tre finestre in entrambi i profili, "
                  "uno studio limitato alle coppie perderebbe il miglioramento osservato al layer 0. "
                  "Per la domanda sulla profondità, la scelta più informativa su questi casi è seguire "
                  "le stesse combinazioni minime ai due lati del primo blocco. Un riscontro su nuove immagini "
                  "richiede di congelare la regola di selezione prima di misurare l'effetto congiunto."]
    elif pairs:
        lines += ["Tra i gruppi esaminati manca un caso che richieda almeno tre finestre in entrambi i profili. "
                  "Per studiare il calo al primo blocco darei priorità alle coppie su immagini nuove, "
                  "mantenendo le regioni fisse fra layer e controllando l'utilità del partner."]
    else:
        lines += ["La classificazione dei casi dipende dal profilo numerico. Prima di trasferire questi "
                  "esempi allo studio della profondità, esaminerei le differenze nelle risposte e negli score."]
    lines += ['',
              "I minimi a una sola profondità lasciano aperto il meccanismo del calo dopo il primo blocco. "
              "La verifica del trasferimento precoce al testo richiede l'intervento sull'attenzione.",
              '', '[Tabella dei casi](cases.csv) · [Tutti i sottoinsiemi di cardinalità minima e relative risposte d’esempio](minima.json)']
    (output/'RESULTS.md').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=OUT/'analysis')
    args=parser.parse_args()
    runs=[line.split() for line in (OUT/'submissions.tsv').read_text().splitlines()]
    export(collect(runs),args.output)
