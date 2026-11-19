"""Validation and budget probe for the window-group pilot (GPU).

Checks, on the first examples of the manifest and every layer:
  batched_vs_engine  batched suffix with reused prefix == measurement_validity Engine.forward
  batch_invariance   batched suffix == the same suffix one set at a time
  engine_vs_hooks    Engine.forward == unmodified model under Engine.intervention hooks
  upstream_paper     our p_first for void / single windows == upstream code path
                     (pruned_config K + SIZE/X/Y, as scripts/v1_5/cal_info/textvqa.sh)
Then runs the full per-record pipeline on the same examples, writes the records,
the margins (void / full / context p_first) and a time budget for the main run.
Exit status 1 if any check fails; everything is still written.
"""
import argparse
import json
import math
import os
import random
from pathlib import Path
import sys
import time

import protocol as P
import run as R

# PRUKEN_ROOT lets the frozen copy in artifacts/<run>/source find the repository.
ROOT = Path(os.environ.get('PRUKEN_ROOT', Path(__file__).resolve().parents[2]))
LOGIT_TOL = .0625          # FP16 logit tolerance used by measurement_validity
LOGPROB_TOL = 2*LOGIT_TOL  # a log-softmax difference is bounded by twice the logit difference
UPSTREAM_P_TOL = .005
CHECK_SIZES = (2, 4, 8, 12)   # 8 = largest group, 12 = context + largest group
SETS_PER_SIZE = 10
UPSTREAM_WINDOWS = [0, 66, 67, 143]
MAX_WALLTIME_H = 7+59/60


def test_sets(rng):
    """Sets batched like production: the void, all 144 singles, 10 random sets per group size.

    Returns (all sets, subset compared one by one with Engine and with B=1).
    """
    sets = [()]+[(w,) for w in range(P.NWIN)]
    for k in CHECK_SIZES:
        chosen = set()
        while len(chosen) < SETS_PER_SIZE:
            chosen.add(tuple(sorted(rng.sample(range(P.NWIN), k))))
        sets += sorted(chosen)
    checked = [()]+[(w,) for w in range(0, P.NWIN, 18)]+[s for s in sets if len(s) > 1]
    return sets, checked


def logprobs_of(logits, targets):
    return logits.log_softmax(-1)[0].gather(1, targets[:, None])[:, 0]


def budget(seconds, layers, count=204, shards=None):
    """Projected hours and shard walltime from measured seconds per example-layer."""
    mean = sum(seconds)/len(seconds)
    total_h = mean*count*len(layers)/3600
    if shards is None:
        shards = max(1, math.ceil(1.5*total_h/6))
    per_shard = min(MAX_WALLTIME_H, 1.5*total_h/shards+.25)
    h, m = int(per_shard), int(round((per_shard-int(per_shard))*60))
    if m == 60:
        h, m = h+1, 0
    return dict(seconds_per_example_layer=mean, measured_records=len(seconds),
                projected_hours=total_h, recommended_shards=shards,
                walltime=f'{h:02d}:{m:02d}:00', fits=1.5*total_h/shards+.25 <= MAX_WALLTIME_H)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--manifest', type=Path, default=R.MANIFEST)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--examples', type=int, default=3)
    p.add_argument('--layers', type=int, nargs='+', default=P.LAYERS)
    p.add_argument('--token-budget', type=int, default=65536)
    p.add_argument('--backend', choices=['flash_attention_2', 'eager'], default='flash_attention_2')
    args = p.parse_args()
    import model as M
    tokenizer, model, processor, models = M.load(args.backend)
    import torch
    sys.path.insert(0, str(ROOT/'experiments/measurement_validity'))
    from engine import Engine
    engine = Engine(model)
    manifest = json.loads(args.manifest.read_text())
    args.output.mkdir(parents=True, exist_ok=False)
    args.shard, args.shards, args.limit = 0, 1, args.examples
    (args.output/'config.json').write_text(json.dumps(R.config_dict(args, args.manifest, models, model), indent=2)+'\n')
    checks = []

    def check(name, example, layer, passed, **info):
        checks.append(dict(check=name, question_id=example.question_id, layer=layer, passed=bool(passed), **info))
        if not passed:
            print(f'CHECK FAILED {name} {example.question_id} layer {layer}: {info}', flush=True)

    records, margins = [], []
    with (args.output/'records.jsonl').open('w') as out:
        for e in manifest['examples'][:args.examples]:
            ex = M.prepare_example(tokenizer, model, processor, e, ROOT/manifest['images_dir'])
            T1 = ex.targets.shape[0]
            for layer in args.layers:
                h = M.prefix(model, ex, layer)
                sets, checked = test_sets(random.Random(f'{P.SEED}:probe:{ex.question_id}:{layer}'))
                batched = dict(zip(sets, M.evaluate(model, ex, h, layer, sets, args.token_budget)))
                single = M.evaluate(model, ex, h, layer, checked, token_budget=1)
                with torch.inference_mode():
                    for s, o in zip(checked, single):
                        b = batched[s]
                        ref = engine.forward(ex.teacher, ex.positions, layer, P.tokens_of(s), last=T1)
                        lp = logprobs_of(ref, ex.targets).tolist()
                        err = max(abs(x-y) for x, y in zip(lp, b['logprobs']))
                        flips = sum(x != y for x, y in zip((ref[0].argmax(-1) == ex.targets).tolist(), b['argmax_ok']))
                        check('batched_vs_engine', ex, layer, err <= LOGPROB_TOL, windows=list(s),
                              max_abs_logprob_error=err, argmax_flag_differences=flips)
                        err = max(abs(x-y) for x, y in zip(o['logprobs'], b['logprobs']))
                        check('batch_invariance', ex, layer, err <= LOGPROB_TOL, windows=list(s), max_abs_logprob_error=err)
                    for s in [checked[1], next(c for c in checked if len(c) == 4)]:
                        tokens = P.tokens_of(s)
                        with engine.intervention(ex.positions, layer, tokens):
                            hooked = model(inputs_embeds=ex.teacher, position_ids=ex.positions, use_cache=False,
                                           return_dict=True).logits[:, -T1:, :].float()
                        manual = engine.forward(ex.teacher, ex.positions, layer, tokens, last=T1)
                        err = (hooked-manual).abs().max().item()
                        check('engine_vs_hooks', ex, layer, err <= LOGIT_TOL, windows=list(s), max_abs_logit_error=err)
                    ours = dict(zip([()]+[(w,) for w in UPSTREAM_WINDOWS],
                                    M.evaluate(model, ex, h, layer, [()]+[(w,) for w in UPSTREAM_WINDOWS], args.token_budget)))
                    try:
                        model.config.pruned_config = dict(K=layer, image_token_start_index=P.OFFSET,
                                                          image_token_length=P.PATCHES, max_num_trunction=P.PATCHES)
                        assert model.model.config.pruned_config is model.config.pruned_config
                        os.environ['SIZE'] = '2'
                        for s, r in ours.items():
                            os.environ.pop('X', None); os.environ.pop('Y', None)
                            if s:
                                x, y = P.upstream_xy(s[0])
                                os.environ['X'], os.environ['Y'] = str(x), str(y)
                            logits = model(input_ids=ex.ids, images=ex.pixels, image_sizes=[ex.size], use_cache=False,
                                           return_dict=True).logits[0, -1].float()
                            upstream = logits.softmax(-1)[ex.reference_ids[0]].item()
                            mine = math.exp(r['logprobs'][0])
                            check('upstream_paper', ex, layer, abs(upstream-mine) <= UPSTREAM_P_TOL, windows=list(s),
                                  upstream_p_first=upstream, ours_p_first=mine)
                    except Exception as error:  # recorded, never silently passed
                        check('upstream_paper', ex, layer, False, error=repr(error))
                    finally:
                        model.config.pruned_config = None
                        for key in ['SIZE', 'X', 'Y']:
                            os.environ.pop(key, None)
                del h
                record = R.process(model, ex, layer, args.token_budget)
                out.write(json.dumps(record)+'\n'); out.flush()
                table = R.condition_table(record['conditions'])
                p = {name: math.exp(table[tuple(s)]['logprobs'][0]) for name, s in
                     [('void', ()), ('full', tuple(range(P.NWIN))), ('context', tuple(record['context']))]}
                margins.append(dict(question_id=ex.question_id, layer=layer, **p, seconds=record['seconds'],
                                    conditions=len(record['conditions']), skipped=record['skipped']))
                records.append(record['seconds'])
                print(f"{ex.question_id} layer {layer}: {len(record['conditions'])} conditions, "
                      f"{record['seconds']:.1f}s, p void {p['void']:.3f} context {p['context']:.3f} full {p['full']:.3f}", flush=True)
                (args.output/'checks.json').write_text(json.dumps(checks, indent=2)+'\n')
    # The first record includes CUDA/kernel warm-up; exclude it when others exist.
    seconds = records[1:] if len(records) > 1 else records
    (args.output/'budget.json').write_text(json.dumps(budget(seconds, P.LAYERS), indent=2)+'\n')
    high_context = sum(m['context'] > .9 for m in margins)
    (args.output/'margins.json').write_text(json.dumps(dict(
        records=margins, context_above_0_9=high_context, total=len(margins)), indent=2)+'\n')
    failed = [c for c in checks if not c['passed']]
    summary = dict(checks=len(checks), failed=len(failed),
                   by_check={n: [sum(c['passed'] for c in checks if c['check'] == n),
                                 sum(c['check'] == n for c in checks)] for n in sorted({c['check'] for c in checks})},
                   budget=json.loads((args.output/'budget.json').read_text()),
                   context_above_0_9=f'{high_context}/{len(margins)}')
    (args.output/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps(summary, indent=2))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
