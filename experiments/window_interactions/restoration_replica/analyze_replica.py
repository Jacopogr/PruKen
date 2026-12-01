"""Audit all 100 enrolled images and compare identical window IDs across the two profiles."""
import csv
import json
import math
from pathlib import Path
from statistics import NormalDist
import sys

from run_replica import ARMS, BASE, COHORT, COHORT_HASH, ROOT, digest, family, method, read, subsets
sys.path.insert(0, str(ROOT/'third_party/information-horizon/llava/eval'))
from m4c_evaluator import TextVQAAccuracyEvaluator

PROFILES = ('fp32', 'fp16')


def estimate(hits, n):
    if not n:
        return dict(events=hits, images=0, proportion=None, wilson95=None)
    z = NormalDist().inv_cdf(.975)
    p = hits / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n)) / den
    radius = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return dict(events=hits, images=n, proportion=p, wilson95=[max(0., center-radius), min(1., center+radius)])


def audit(entry, profile, signature, evaluator):
    q = entry['question_id']
    data = read(BASE/'cases'/profile/f'{q}.json')
    assert (data['image'], data['question'], data['precision']) == (entry['image_id'], q, profile)
    assert data['method'] == signature and data['backend'] == 'LlamaSdpaAttention'
    lookup = evaluator._compute_answer_scores(entry['reference_answers'])
    ceiling = round(max(lookup.values()), 10)
    assert ceiling == data['ceiling']
    scores = {}
    truncated = 0
    for arm, rows in data['rows'].items():
        table = {}
        for r in rows:
            ws = tuple(r['windows'])
            assert ws == tuple(sorted(set(ws))) and ws not in table
            assert r['score'] == round(lookup.get(evaluator.answer_processor(r['text']), 0.), 10)
            ids = r['ids']
            assert 0 < len(ids) <= 128 and (ids[-1] == 2 or len(ids) == 128) and 2 not in ids[:-1]
            truncated += ids[-1] != 2
            table[ws] = r
        scores[arm] = table
    assert set(scores) == set(ARMS)
    possible = set(family(entry))
    before = scores['k0']
    assert () in before and before.keys() <= possible
    empty = before[()]['score']
    wins = {s for s,r in before.items() if r['score'] > empty}
    # Each skipped set has a measured proper witness or a ceiling certificate.
    for ws in possible - before.keys():
        assert empty == ceiling or any(s in wins for s in subsets(ws) if s != ws)
    minima = sorted(s for s in wins if len(s) >= 3 and all(t not in wins for t in subsets(s) if t != s))
    assert minima == [tuple(s) for s in data['targets']]
    required = {t for s in minima for t in subsets(s)}
    for a in ARMS[1:]:
        assert set(scores[a]) == required
    checks = {'k0_retained'}
    if minima:
        checks.update(a + suffix for a in ARMS[1:] for suffix in ('_retained','_empty'))
    assert set(data['checks']) == checks
    assert max(data['checks'].values()) <= (.001 if profile == 'fp32' else .0625)
    contrasts = []
    restored = set()
    for ws in minima:
        minimal = {}
        for a in ARMS:
            table = scores[a]
            proper = [table[t]['score'] for t in subsets(ws) if t != ws]
            base, joint = table[()], table[ws]
            minimal[a] = joint['score'] > base['score'] and max(proper) <= base['score']
            contrasts.append(dict(question=q, image=entry['image_id'], precision=profile, windows=list(ws), arm=a,
                                  empty=base['text'], joint=joint['text'], empty_score=base['score'],
                                  joint_score=joint['score'], best_proper=max(proper), minimal=minimal[a]))
        assert minimal['k0']
        if minimal['prompt_blocked'] and not minimal['ordinary']:
            restored.add(ws)
    return dict(minima=set(minima), restored=restored, contrasts=contrasts, truncated=truncated,
                conditions=sum(map(len,scores.values())), k0_measured=len(before), k0_family=len(possible),
                job=data['job'], max_logit_error=max(data['checks'].values()))


def write_csv(path, fields, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def analyze():
    assert digest(COHORT) == COHORT_HASH
    entries = read(COHORT)['examples']
    assert len(entries) == len({e['image_id'] for e in entries}) == len({e['question_id'] for e in entries}) == 100
    evaluator = TextVQAAccuracyEvaluator()
    signature = method()
    images, contrasts = [], []
    stats = {}
    jobs = set()
    for e in entries:
        per_profile = {}
        row = dict(question=e['question_id'], image=e['image_id'])
        for p in PROFILES:
            r = audit(e, p, signature, evaluator)
            per_profile[p] = r
            jobs.add(r['job'])
            contrasts.extend(r['contrasts'])
            row[p+'_k0'] = len(r['minima'])
            row[p+'_restored'] = len(r['restored'])
            agg = stats.setdefault(p, dict(conditions=0, truncated=0, k0_measured=0, k0_family=0, max_logit_error=0.))
            for k in ('conditions','truncated','k0_measured','k0_family'):
                agg[k] += r[k]
            agg['max_logit_error'] = max(agg['max_logit_error'], r['max_logit_error'])
        def common(key):
            return sorted(per_profile['fp32'][key] & per_profile['fp16'][key])
        row.update(common_k0=common('minima'), common_restored=common('restored'))
        images.append(row)
    eligible = sum(bool(r['common_k0']) for r in images)
    hits = sum(bool(r['common_restored']) for r in images)
    summary = dict(primary=estimate(hits, len(images)), conditional=estimate(hits, eligible),
                   common_k0_groups=sum(len(r['common_k0']) for r in images),
                   restored_groups=sum(len(r['common_restored']) for r in images), per_precision=stats,
                   jobs=sorted(jobs), method=signature)
    dest = BASE/'analysis'
    dest.mkdir(exist_ok=True)
    write_csv(dest/'images.csv', images[0].keys(), images)
    fields = ['question','image','precision','windows','arm','empty','joint','empty_score','joint_score','best_proper','minimal']
    write_csv(dest/'contrasts.csv', fields, contrasts)
    (dest/'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
    def show(rate):
        if rate['proportion'] is None:
            return 'quota indefinita (0 immagini eleggibili)'
        lo, hi = rate['wilson95']
        return f"{rate['events']}/{rate['images']} ({100*rate['proportion']:.1f}%, IC 95% Wilson [{100*lo:.2f}%, {100*hi:.2f}%])"
    lines = ['# Replica su immagini nuove di TextVQA', '',
             f"Su tutte le immagini arruolate il ripristino concorde riguarda **{show(summary['primary'])}**. "
             f"Tra le immagini con almeno un gruppo minimo K0 comune alle due precisioni riguarda **{show(summary['conditional'])}**.",
             '', f"Abbiamo identificato {summary['common_k0_groups']} gruppi K0 minimi comuni di almeno tre finestre. "
             f"Il numero di gruppi che perdono la minimalità al K1 ordinario e la recuperano al K1 con lettura visiva "
             f"del prompt bloccata nel primo blocco, con gli stessi ID in entrambe le precisioni, è {summary['restored_groups']}.",
             '', '| Precisione | Condizioni generate totali | Sottoinsiemi distinti K0 | Generati K0 | Dedotti non minimi K0 | Generazioni troncate |',
             '|---|---:|---:|---:|---:|---:|']
    for p, s in stats.items():
        lines.append(f"| {p} | {s['conditions']} | {s['k0_family']} | {s['k0_measured']} | {s['k0_family']-s['k0_measured']} | {s['truncated']} |")
    lines += ['', 'Le frequenze riguardano due gruppi casuali di otto finestre per immagine, il decoding greedy '
              'di LLaVA-1.5-7B e TextVQA con OCR. I conteggi dei gruppi comprendono più osservazioni sulla stessa immagine.',
              '', '[Protocollo](../PROTOCOL.txt) · [Esito per immagine](images.csv) · [Gruppi e risposte](contrasts.csv) · [Audit](summary.json)', '']
    (dest/'RESULTS.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    analyze()
