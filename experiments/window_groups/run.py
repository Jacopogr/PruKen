"""Window-group pilot runner: one JSONL record per (example, layer).

Per example and layer:
  A. void, full (all 144 windows) and the 144 single windows;
  B. rank eligible windows by single gain on p_first (paper metric), build the
     primary groups, the context and the context-comparison groups;
  C. evaluate every new distinct set: context, context + each eligible window,
     primary groups, context + context groups.
Interrupted shards resume: completed (example, layer) records are skipped.
"""
import argparse
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import time

import protocol as P

# PRUKEN_ROOT lets the frozen copy in artifacts/<run>/source find the repository.
ROOT = Path(os.environ.get('PRUKEN_ROOT', Path(__file__).resolve().parents[2]))
MANIFEST = Path(__file__).with_name('manifest.json')


def completed_keys(path):
    """(question_id, layer) of complete records; a truncated last line is ignored."""
    keys = set()
    if not Path(path).exists():
        return keys
    for line in Path(path).read_text().splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        keys.add((record['question_id'], record['layer']))
    return keys


def prepare_append(path):
    """Drop a truncated last line (interrupted write) so the next record starts on its own line."""
    path = Path(path)
    if not path.exists():
        return
    data = path.read_bytes()
    if data and not data.endswith(b'\n'):
        path.write_bytes(data[:data.rfind(b'\n')+1])


def plan_sets(groups, context, eligible):
    """Distinct sorted window sets needed after the singles (phase C)."""
    context = sorted(context)
    sets = {tuple(context)}
    sets.update(tuple(sorted(context+[w])) for w in eligible if w not in context)
    for g in groups:
        if g['comparison'] == 'primary':
            sets.add(tuple(sorted(g['windows'])))
        else:
            sets.add(tuple(sorted(context+list(g['windows']))))
    return sorted(sets, key=lambda s: (len(s), s))


def condition_table(conditions):
    return {tuple(c['windows']): c for c in conditions}


def single_gains(table, base, windows):
    """p_first gain of base + w over base, for each w."""
    base = tuple(sorted(base))
    p0 = math.exp(table[base]['logprobs'][0])
    return {w: math.exp(table[tuple(sorted(base+(w,)))]['logprobs'][0])-p0 for w in windows}


def process(model, ex, layer, token_budget):
    """All conditions and groups of one example at one boundary layer."""
    import model as M
    started = time.perf_counter()
    h = M.prefix(model, ex, layer)
    cos = M.cosine(M.window_features(h, ex))
    attention = M.pertinence(model, h, ex, layer)
    first = [(), tuple(range(P.NWIN))]+[(w,) for w in range(P.NWIN)]
    conditions = [dict(windows=list(s), **r) for s, r in zip(first, M.evaluate(model, ex, h, layer, first, token_budget))]
    table = condition_table(conditions)
    gains = single_gains(table, (), range(P.NWIN))
    eligible = P.eligible_windows(ex.width, ex.height)
    ranked = P.rank_windows(gains, eligible)
    primary = P.build_groups(ex.question_id, layer, 'primary', ranked, cos, attention)
    context = P.context_windows(ranked)
    secondary = P.build_groups(ex.question_id, layer, 'context', ranked, cos, attention, excluded=context)
    skipped = [c for c, g in [('primary', primary), ('context', secondary)] if not g]
    new = [s for s in plan_sets(primary+secondary, context, eligible) if s not in table]
    conditions += [dict(windows=list(s), **r) for s, r in zip(new, M.evaluate(model, ex, h, layer, new, token_budget))]
    M.synchronize()
    return dict(question_id=ex.question_id, layer=layer, reference_ids=ex.reference_ids,
                width=ex.width, height=ex.height, eligible=eligible,
                gains_p_first=[gains[w] for w in range(P.NWIN)], ranked=ranked,
                attention=attention.tolist(), context=context, skipped=skipped,
                groups=primary+secondary, conditions=conditions,
                seconds=time.perf_counter()-started)


def config_dict(args, manifest_path, models, model):
    import torch
    return dict(manifest=str(manifest_path), manifest_sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
                shard=args.shard, shards=args.shards, layers=args.layers, limit=args.limit,
                token_budget=args.token_budget, backend=args.backend, dtype=str(next(model.parameters()).dtype),
                pbs_job=os.environ.get('PBS_JOBID'), host=os.uname().nodename,
                gpu=torch.cuda.get_device_name(0), cuda=torch.version.cuda, models=models,
                versions={x: importlib.metadata.version(x) for x in ['torch', 'transformers', 'flash-attn', 'numpy']},
                protocol=dict(sizes=P.SIZES, context_size=P.CONTEXT_SIZE, random_draws=P.RANDOM_DRAWS,
                              seed=P.SEED, criteria=P.CRITERIA, max_padding=P.MAX_PADDING),
                teacher_forcing='prompt + all reference tokens; logprobs of reference then EOS; prefix before the boundary unpruned')


def select_examples(manifest, shard, shards, limit):
    examples = manifest['examples'][shard::shards]
    return examples[:limit] if limit else examples


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--manifest', type=Path, default=MANIFEST)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--shard', type=int, default=0)
    p.add_argument('--shards', type=int, default=1)
    p.add_argument('--limit', type=int, default=0, help='first N examples of this shard (0 = all)')
    p.add_argument('--layers', type=int, nargs='+', default=P.LAYERS)
    p.add_argument('--token-budget', type=int, default=65536, help='tokens per batched forward')
    p.add_argument('--backend', choices=['flash_attention_2', 'eager'], default='flash_attention_2')
    args = p.parse_args(argv)
    assert 0 <= args.shard < args.shards
    import model as M
    tokenizer, model, processor, models = M.load(args.backend)
    manifest = json.loads(args.manifest.read_text())
    args.output.mkdir(parents=True, exist_ok=True)
    config = config_dict(args, args.manifest, models, model)
    config_path = args.output/'config.json'
    if config_path.exists():
        previous = json.loads(config_path.read_text())
        for key in ['manifest_sha256', 'shard', 'shards', 'layers', 'limit', 'backend']:
            assert previous[key] == config[key], f'resume with a different {key}'
    else:
        config_path.write_text(json.dumps(config, indent=2)+'\n')
    records = args.output/'records.jsonl'
    done = completed_keys(records)
    examples = select_examples(manifest, args.shard, args.shards, args.limit)
    prepare_append(records)
    with records.open('a') as out:
        for e in examples:
            todo = [layer for layer in args.layers if (e['question_id'], layer) not in done]
            if not todo:
                continue
            ex = M.prepare_example(tokenizer, model, processor, e, ROOT/manifest['images_dir'])
            for layer in todo:
                record = process(model, ex, layer, args.token_budget)
                out.write(json.dumps(record)+'\n'); out.flush()
                print(f"{e['question_id']} layer {layer}: {len(record['conditions'])} conditions, "
                      f"{len(record['groups'])} groups, {record['seconds']:.1f}s", flush=True)
    done = completed_keys(records)
    expected = {(e['question_id'], layer) for e in examples for layer in args.layers}
    assert expected <= done, f'{len(expected-done)} records missing'
    (args.output/'complete.json').write_text(json.dumps(dict(status='complete', records=len(expected),
        examples=len(examples), layers=args.layers), indent=2)+'\n')


if __name__ == '__main__':
    main()
