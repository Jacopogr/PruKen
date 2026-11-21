"""Verify the full subset lattice and report restoration by image and group."""
import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path
from statistics import mean

from run_study import ARMS, HERE, MANIFEST, SELECTION, design, digest, historical, read
from analyze_read import arm
from m4c_evaluator import TextVQAAccuracyEvaluator

PROFILES = ('fp32', 'fp16')
CLASSES = ('minimal', 'proper_improves', 'no_gain')


def classify(row):
    if row['minimal']:
        return 'minimal'
    if row['joint_score'] > row['empty_score']:
        return 'proper_improves'
    return 'no_gain'


def audit(run, profile, retained):
    manifest = read(MANIFEST)
    examples = {e['question_id']: e for e in manifest['examples']}
    done = read(run / profile / 'complete.json')
    assert done['precision'] == profile and run.name == 'run-' + done['job']
    assert done['selection_sha256'] == digest(SELECTION) and done['manifest_sha256'] == digest(MANIFEST)
    assert done['backend'] == 'LlamaSdpaAttention'
    probes = done['checks']
    assert len(probes) == 14 and {(r['q'], r['arm']) for r in probes} == {(q, a) for q in retained for a in ARMS}
    max_error = max(max(r['retained_logit_error'], r['empty_logit_error']) for r in probes)
    assert max_error <= (0.001 if profile == 'fp32' else 0.0625)
    expected = {(q, a, ws) for q, sets in retained.items() for a in ARMS for ws in sets}
    evaluator = TextVQAAccuracyEvaluator()
    rows = {}
    with (run / profile / 'conditions.jsonl').open() as f:
        for line in f:
            r = json.loads(line)
            q = r['question']
            e = examples[q]
            key = q, r['arm'], tuple(r['windows'])
            assert key in expected and key not in rows and e['image_id'] == r['image']
            variants = e['answer_variants']
            mass = 0.
            for v, logps in zip(variants, r['variant_logps'], strict=True):
                assert len(v['token_ids']) == len(logps) and all(math.isfinite(x) and x <= 0 for x in logps)
                mass += v['textvqa_weight'] * math.exp(sum(logps))
            assert math.isclose(mass, r['mass'], abs_tol=1e-12, rel_tol=1e-10)
            score = evaluator.eval_pred_list([dict(pred_answer=r['text'], gt_answers=e['reference_answers'])])
            assert round(score, 10) == r['score']
            assert 0 < len(r['ids']) <= manifest['max_new_tokens'] and (r['ids'][-1] != 2) == r['truncated']
            rows[key] = r
    assert rows.keys() == expected
    old = historical(profile)
    assert all(rows[k]['ids'] == r['ids'] and rows[k]['score'] == r['score'] for k, r in old.items())
    mass_error = max(abs(rows[k]['mass'] - r['mass']) for k, r in old.items())
    assert mass_error <= (1e-6 if profile == 'fp32' else .002)
    return rows, dict(conditions=len(rows), historical_repeats=len(old), historical_token_or_score_changes=0,
                      max_historical_mass_error=mass_error, backend=done['backend'], probes=probes,
                      max_logit_error=max_error, truncated=sum(r['truncated'] for r in rows.values()))


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def analyze(run):
    cases, retained = design()
    groups = [(c['question'], tuple(ws)) for c in cases for ws in c['minimum_sets']]
    with (HERE.parent / 'first_block/results/contrasts.csv').open() as f:
        before_block = {(r['profile'], int(r['question']), tuple(map(int, r['windows'].split(',')))): r
                        for r in csv.DictReader(f) if r['layer'] == '0'}
    minima = {key for key, r in before_block.items() if r['minimal'] == 'True'}
    assert minima == {(p, q, ws) for p in PROFILES for q, ws in groups}
    audits, metrics, assignments = {}, {}, {}
    contrasts, conditions = [], []
    for p in PROFILES:
        raw, audits[p] = audit(run, p, retained)
        for (q, a, ws), r in sorted(raw.items()):
            conditions.append(dict(precision=p, question=q, image=r['image'], arm=a, windows=list(ws),
                                   score=r['score'], text=r['text'], mass=r['mass'], ids=r['ids'], truncated=r['truncated']))
        metrics[p] = {}
        for a in ARMS:
            per_question = {q: [] for q in retained}
            for q, ws in groups:
                row = arm(raw, q, a, ws)
                category = classify(row)
                assignments[p, a, q, ws] = category
                assert a != 'ordinary' or category != 'minimal'
                per_question[q].append(row)
                contrasts.append(dict(precision=p, question=q, arm=a, windows=list(ws), category=category, **row))
            metrics[p][a] = {k: mean(mean(r[k] for r in rows) for rows in per_question.values())
                             for k in ('empty_score', 'joint_score', 'best_proper', 'joint_mass', 'empty_mass', 'gain', 'excess')}
            metrics[p][a]['counts'] = dict(Counter(assignments[p, a, q, ws] for q, ws in groups))
    images = []
    for q in sorted(retained):
        counts = Counter()
        restored = []
        for question, ws in groups:
            if question != q:
                continue
            fp32, fp16 = (assignments[p, 'prompt_blocked', q, ws] for p in PROFILES)
            counts[fp32 if fp16 == fp32 else 'discordant'] += 1
            if fp32 == fp16 == 'minimal':
                restored.append(list(ws))
        images.append(dict(question=q, counts=dict(counts), restored=restored))
    n_images = sum(bool(im['restored']) for im in images)
    n_groups = sum(len(im['restored']) for im in images)
    summary = dict(run=run.name, selection_sha256=digest(SELECTION), manifest_sha256=digest(MANIFEST),
                   images_with_restoration=n_images, restored_groups=n_groups, images=images, metrics=metrics, audits=audits)
    dest = run / 'analysis'
    dest.mkdir(exist_ok=True)
    (dest / 'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
    write_csv(dest / 'contrasts.csv', contrasts)
    write_csv(dest / 'conditions.csv', conditions)
    lines = ['# Minimalità dopo il blocco della lettura visiva del prompt', '',
             f'Al layer 1 lo stesso gruppo recupera la minimalità in entrambe le precisioni su **{n_images}/7 immagini**. '
             f'Questo accade per **{n_groups}/22 combinazioni**. Tutte e 22 erano minime al layer 0 in entrambe le precisioni. '
             'Con attenzione ordinaria nessuna è minima al layer 1.', '',
             'Il gruppo è minimo quando, nella stessa condizione, la sua risposta greedy supera lo score TextVQA del vuoto '
             'e ogni sottoinsieme proprio ottiene al massimo lo score del vuoto. La tabella conta le combinazioni '
             'per domanda dopo il blocco di tutte le chiavi visive accessibili al prompt nel primo blocco del decoder.', '',
             '| Domanda | Minime in entrambe | Migliorano, anche con meno finestre | Nessun guadagno sul vuoto | Classificazione discorde |',
             '|---:|---:|---:|---:|---:|']
    for im in images:
        counts = im['counts']
        lines.append('| ' + ' | '.join(map(str, [im['question'], *(counts.get(k, 0) for k in (*CLASSES, 'discordant'))])) + ' |')
    lines.extend(['', 'Le medie assegnano lo stesso peso a ciascuna immagine, dopo la media delle combinazioni al suo interno.', '',
                  '| Precisione | Lettura del prompt | Score vuoto (%) | Score gruppo (%) | Massa vuoto (%) | Massa gruppo (%) | Guadagno massa (pp) |',
                  '|---|---|---:|---:|---:|---:|---:|'])
    for p in PROFILES:
        for a in ARMS:
            m = metrics[p][a]
            values = [100 * m[k] for k in ('empty_score', 'joint_score', 'empty_mass', 'joint_mass', 'gain')]
            label = 'ordinaria' if a == 'ordinary' else 'bloccata'
            lines.append(f'| {p} | {label} | ' + ' | '.join(f'{v:.2f}' for v in values) + ' |')
    lines.extend(['', '### Risposte per gli stessi gruppi nei tre interventi', '',
                  'Per ogni immagine con ripristino mostriamo il primo gruppo ripristinato in ordine di ID. '
                  'Includiamo anche la domanda sul mese (34983), esaminata nello studio precedente. '
                  'Le risposte e il miglior punteggio dei sottoinsiemi propri sono in FP32.', '',
                  '| Domanda | Finestre | Intervento | Risposta vuoto (score) | Risposta gruppo (score) | Miglior score con meno finestre |',
                  '|---:|---|---|---|---|---:|'])
    for im in images:
        q = im['question']
        if not im['restored'] and q != 34983:
            continue
        ws = min(im['restored']) if im['restored'] else list(next(ws for query, ws in groups if query == q))
        k0 = before_block['fp32', q, tuple(ws)]
        records = [('K0 ordinario', k0['empty_text'], k0['empty_score'], k0['text'], k0['score'], k0['best_proper_score'])]
        for a, label in zip(ARMS, ('K1 ordinario', 'K1 lettura bloccata')):
            r = next(r for r in contrasts if (r['precision'], r['question'], r['arm'], r['windows']) == ('fp32', q, a, ws))
            records.append((label, r['empty_text'], r['empty_score'], r['joint_text'], r['joint_score'], r['best_proper']))
        for label, empty, es, joint, js, best in records:
            lines.append(f'| {q} | {ws} | {label} | {empty} ({float(es):g}) | {joint} ({float(js):g}) | {float(best):g} |')
    lines += ['', 'Per ciascuna precisione abbiamo verificato 298 condizioni distinte. Le 149 condizioni ordinarie e i sette vuoti '
              'con lettura bloccata riproducono i token generati e gli score storici. I contrasti sono descrittivi su immagini '
              'selezionate per la minimalità al layer 0.', '',
              '[Protocollo](../PROTOCOL.md) · [Risposte per sottoinsieme](conditions.csv) · '
              '[Contrasti per gruppo](contrasts.csv) · [Controlli numerici e gruppi ripristinati](summary.json)', '']
    (dest / 'RESULTS.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('run', type=Path)
    analyze(parser.parse_args().run)
