"""Greedy subset interventions on the frozen fresh cohort, with per-image checkpoints."""
import argparse
import json
import os
import sys
from pathlib import Path

from design_replica import BASE, COHORT, HERE, PARTS, ROOT, SEED, digest, family, freeze, read, subsets
sys.path.insert(0, str(HERE.parent / 'visual_access'))
from measure import embed_prompt, load_runtime
from routes import check_routes, restrict_access
from design import patches

ARMS = ('k0', 'ordinary', 'prompt_blocked')
COHORT_HASH = '37f8a018cf88b61904e443228c360b414f72b61488b0b054b5c1d1fc81819157'


def method():
    paths = [COHORT, HERE/'PROTOCOL.txt', HERE/'run_replica.py', HERE/'design_replica.py',
             HERE.parent/'visual_access/routes.py', HERE.parent/'prompt_read/experiment.py',
             ROOT/'experiments/measurement_validity/engine.py', HERE.parent/'design.py',
             ROOT/'third_party/information-horizon/llava/eval/m4c_evaluator.py']
    return {str(p.relative_to(ROOT)): digest(p) for p in paths}


def decode(engine, tokenizer, embeds, windows, boundary, score_lookup, normalize):
    import torch
    from transformers.cache_utils import DynamicCache
    n = embeds.shape[1]
    pos = torch.arange(n, device=embeds.device)[None]
    keep = patches(windows)
    cache = DynamicCache()
    logits = engine.forward(embeds, pos, boundary, keep, cache=cache)
    ids = []
    for step in range(128):
        token = int(logits[0, 0].argmax())
        ids.append(token)
        if token == tokenizer.eos_token_id or step == 127:
            break
        next_token = torch.tensor([[token]], device=embeds.device)
        hidden = engine.model.model.embed_tokens(next_token)
        logits = engine.forward(hidden, pos[:, -1:] + step + 1, boundary, keep, cache=cache, prefill=False)
    text = tokenizer.decode(ids, skip_special_tokens=True).strip()
    score = round(score_lookup.get(normalize(text), 0.), 10)
    return dict(windows=windows, score=score, text=text, ids=ids)


def search_k0(sets, evaluate, ceiling):
    empty = evaluate(())
    rows = [empty]
    minima = []
    if empty['score'] < ceiling:
        for ws in sets:
            if not ws or any(witness.issubset(ws) for witness in minima):
                continue
            row = evaluate(ws)
            rows.append(row)
            if row['score'] > empty['score']:
                minima.append(frozenset(ws))
    return rows, sorted(tuple(sorted(g)) for g in minima if len(g) >= 3)


def measure_image(entry, runtime, profile):
    import torch
    from transformers.cache_utils import DynamicCache
    engine, tok, processor, evaluator, dtype, _ = runtime
    embeds = embed_prompt(entry, engine.model, tok, processor, dtype)
    n = embeds.shape[1]
    lookup = evaluator._compute_answer_scores(entry['reference_answers'])
    ceiling = round(max(lookup.values()), 10)
    def generate(ws, layer):
        return decode(engine, tok, embeds, ws, layer, lookup, evaluator.answer_processor)
    rows, targets = search_k0(family(entry), lambda ws: generate(ws, 0), ceiling)
    result = {'k0': rows}
    follow = sorted({s for ws in targets for s in subsets(ws)}, key=lambda s: (len(s), s))
    errors = {}
    continuation = engine.model.model.embed_tokens(torch.tensor([[rows[0]['ids'][0]]], device=embeds.device))
    pos = torch.arange(n + 1, device=embeds.device)[None]
    for a in ARMS:
        boundary = int(a != 'k0')
        blocked = a == 'prompt_blocked'
        if boundary and not follow:
            result[a] = []
            continue
        if boundary:
            _, errors[a + '_empty'] = check_routes(engine, embeds, continuation, blocked, False)
        with restrict_access(engine, n, blocked, False):
            keep = patches(targets[0] if targets else (entry['groups'][0][0],))
            cache = DynamicCache()
            first = engine.forward(embeds, pos[:, :n], boundary, keep, cache=cache)
            second = engine.forward(continuation, pos[:, n:], boundary, keep, cache=cache, prefill=False)
            with engine.intervention(pos, boundary, keep):
                ref = engine.model(inputs_embeds=torch.cat((embeds, continuation), 1), position_ids=pos,
                                   use_cache=False, return_dict=True).logits[:, -2:, :].float()
            error = (torch.cat((first, second), 1) - ref).abs().max().item()
            assert error <= (.001 if profile == 'fp32' else .0625), (entry['question_id'], a, error)
            errors[a + '_retained'] = error
            if boundary:
                result[a] = [generate(ws, 1) for ws in follow]
    return dict(question=entry['question_id'], image=entry['image_id'], precision=profile, rows=result,
                ceiling=ceiling, targets=targets, checks=errors, job=os.environ['PBS_JOBID'])


def main(part, profile):
    import torch
    assert 0 <= part < PARTS and digest(COHORT) == COHORT_HASH
    signature = method()
    db = BASE/'cases'/profile
    db.mkdir(parents=True, exist_ok=True)
    runtime = load_runtime(profile, SEED)
    backend = type(runtime[0].model.model.layers[0].self_attn).__name__
    assert backend == 'LlamaSdpaAttention'
    with torch.inference_mode():
        for entry in read(COHORT)['examples'][part::PARTS]:
            q = entry['question_id']
            path = db/f'{q}.json'
            if path.exists():
                old = read(path)
                assert old['method'] == signature and old['question'] == q and old['precision'] == profile
                continue
            outcome = measure_image(entry, runtime, profile)
            freeze(path, dict(outcome, method=signature, backend=backend, torch=torch.__version__))
            print(profile, q, 'complete', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('part', type=int)
    parser.add_argument('precision', choices=('fp32', 'fp16'))
    args = parser.parse_args()
    main(args.part, args.precision)
