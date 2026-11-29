"""GPU measurement: three window maps per layer, Fig. 6b pruning arms, greedy answers.

One GPU per PBS job; atomic per-question records allow resuming and chunking.
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from transformers.cache_utils import DynamicCache

from rules import BUDGETS, EOS, FULL, HERE, LAYERS, ROOT, WINDOWS, free_running_score, ranking, read, selections
sys.path.insert(0, str(HERE.parent / 'criterion_budget'))
from run import Engine, generate, maps_for_sets, upstream_checks, wm  # noqa: E402

TOL = .005


def visual_keep(sets, n):
    return torch.tensor([list(range(35)) + [35 + t for t in s] + list(range(611, n)) for s in sets], device='cuda')


def run_layers(layers, h, pos, cache):
    for layer in layers:
        h = layer(h, attention_mask=None, position_ids=pos, past_key_value=cache,
                  output_attentions=False, use_cache=True)[0]
    return h


def free_running(model, ex, layer, sets, batch):
    """Criterion S for many kept sets at once.

    Layers before the boundary read the whole prompt once; their cache is shared
    (expanded) across the batch. Each row then decodes greedily with only its kept
    visual rows from the boundary on. At step t we record p(reference token t)
    under the row's own generated prefix, for t < len(reference).
    """
    layers = model.model.layers
    assert all('FlashAttention' in type(l.self_attn).__name__ for l in layers)
    ref = torch.tensor(ex.reference_ids, device='cuda')
    T, n = len(ref), ex.n
    pos = ex.positions[:, :n]
    lower = DynamicCache()
    h = run_layers(layers[:layer], ex.embeds, pos, lower)
    all_probs, all_eos = [], []
    for start in range(0, len(sets), batch):
        chunk = sets[start:start + batch]
        B = len(chunk)
        cache = DynamicCache()
        for i in range(layer):
            cache.key_cache.append(lower.key_cache[i].expand(B, -1, -1, -1).contiguous())
            cache.value_cache.append(lower.value_cache[i].expand(B, -1, -1, -1).contiguous())
        keep = visual_keep(chunk, n)
        hb = run_layers(layers[layer:], h[0][keep], pos[0][keep], cache)
        logits = model.lm_head(model.model.norm(hb[:, -1])).float()
        probs = torch.empty(B, T, dtype=torch.float64, device='cuda')
        eos = torch.full((B,), -1, dtype=torch.long, device='cuda')
        for t in range(T):
            probs[:, t] = logits.softmax(-1)[:, ref[t]].double()
            token = logits.argmax(-1)
            eos[(token == EOS) & (eos < 0)] = t
            if t == T - 1:
                break
            step = model.model.embed_tokens(token)[:, None]
            hs = run_layers(layers, step, torch.full((B, 1), n + t, device='cuda'), cache)
            logits = model.lm_head(model.model.norm(hs[:, -1])).float()
        all_probs.extend(probs.tolist())
        all_eos.extend(None if e < 0 else e for e in eos.tolist())
    return [free_running_score(p, e) for p, e in zip(all_probs, all_eos)], all_probs, all_eos


def free_running_reference(engine, ex, layer, tokens):
    """Independent single-set S through Engine's cached decoding (used in checks only)."""
    cache, pos = DynamicCache(), ex.positions[:, :ex.n]
    logits = engine.forward(ex.embeds, pos, layer, tokens, cache=cache)
    probs, eos = [], None
    for t, target in enumerate(ex.reference_ids):
        probs.append(float(logits[0, 0].softmax(-1)[target]))
        token = int(logits[0, 0].argmax())
        if token == EOS:
            eos = t
            break
        if t < len(ex.reference_ids) - 1:
            h = engine.model.model.embed_tokens(torch.tensor([[token]], device='cuda'))
            logits = engine.forward(h, pos[:, -1:] + t + 1, layer, tokens, cache=cache, prefill=False)
    return free_running_score(probs, eos)


def native_error(engine, ex, layer, tokens):
    """Engine prefill vs native decoder with pruning hooks (no cache)."""
    pos = ex.positions[:, :ex.n]
    direct = engine.forward(ex.embeds, pos, layer, tokens, cache=DynamicCache())
    with engine.intervention(pos, layer, tokens):
        native = engine.model(inputs_embeds=ex.embeds, position_ids=pos, use_cache=False).logits[:, -1:]
    return (native.float().softmax(-1) - direct.softmax(-1)).abs().max().item()


def checks(model, engine, ex, layer, maps, s_values):
    out = {}
    first_sel = {f'{b}/first': tuple(sorted(ranking(maps['A'])[:b])) for b in (4, 72, 144)}
    out['upstream_p1_errors'] = upstream_checks(model, ex, layer, dict(first=maps['A']), first_sel)
    out['s_reference_errors'] = [abs(free_running_reference(engine, ex, layer, WINDOWS[w]) - s_values[w])
                                 for w in (0, 66, 143)]
    out['native_errors'] = [native_error(engine, ex, layer, first_sel['72/first']), native_error(engine, ex, layer, ())]
    assert max(out['s_reference_errors']) <= TOL and max(out['native_errors']) <= TOL, out
    return out


@torch.inference_mode()
def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('out', type=Path)
    cli.add_argument('--start', type=int, default=0)
    cli.add_argument('--stop', type=int)
    cli.add_argument('--checks', type=int, default=2, help='run validation on manifest entries below this index')
    a = cli.parse_args()
    manifest = HERE / 'input.json'
    m = read(manifest)
    fingerprint = hashlib.sha256(manifest.read_bytes()).hexdigest()
    a.out.mkdir(parents=True, exist_ok=True)
    tokenizer, model, processor, _ = wm.load()
    assert tokenizer.eos_token_id == EOS
    from llava.conversation import conv_templates
    from llava.eval.m4c_evaluator import TextVQAAccuracyEvaluator
    evaluator = TextVQAAccuracyEvaluator()
    engine = Engine(model)
    for i, e in enumerate(m['examples'][a.start:a.stop], a.start):
        dest = a.out / f"{e['question_id']}.json"
        if dest.exists():
            assert read(dest)['manifest_sha256'] == fingerprint
            continue
        started = time.perf_counter()
        conv = conv_templates['vicuna_v1'].copy()
        conv.append_message(conv.roles[0], '<image>\n' + e['prompt'])
        conv.append_message(conv.roles[1], None)
        ex = wm.prepare_example(tokenizer, model, processor,
                                dict(e, reference_ids=e['reference_token_ids'], rendered_prompt=conv.get_prompt()),
                                (ROOT / e['image_path']).parent)
        paths = e['criterion_paths']
        assert all(len(p) > 1 and p[-1] == EOS for p in paths)

        def decode(layer, tokens):
            row = generate(engine, tokenizer, ex, layer, tokens)
            row['tokens'] = list(row['tokens'])
            row['score'] = evaluator.eval_pred_list([dict(pred_answer=row['text'], gt_answers=e['reference_answers'])])
            return row

        record = dict(question_id=e['question_id'], image_id=e['image_id'], manifest_sha256=fingerprint,
                      full=decode(0, FULL), layers={})
        torch.cuda.reset_peak_memory_stats()
        for k in LAYERS:
            ts = time.perf_counter()
            size = max(1, min(48, 12000 // (ex.n - 576 + max(map(len, paths)) + 4)))
            tf = maps_for_sets(model, ex, k, paths, WINDOWS, size)
            s_values, s_probs, s_eos = free_running(model, ex, k, WINDOWS, 48)
            step1 = [p[0] for p in s_probs]
            step1_error = float(np.max(np.abs(np.array(step1) - np.array(tf['first']))))
            assert step1_error <= TOL, (e['question_id'], k, step1_error)
            maps = dict(A=tf['first'], C=tf['simple'], S=s_values)
            assert all(len(v) == 144 and np.isfinite(v).all() for v in maps.values())
            map_seconds = time.perf_counter() - ts
            layer_checks = checks(model, engine, ex, k, maps, s_values) if i < a.checks else None
            ts = time.perf_counter()
            selected = selections(e['question_id'], maps)
            outputs, index = [], {}
            for tokens in dict.fromkeys(selected.values()):
                index[tokens] = len(outputs)
                outputs.append(decode(k, tokens))
            record['layers'][k] = dict(maps=maps, s_probs=s_probs, s_eos=s_eos, step1_error=step1_error,
                                       checks=layer_checks, map_seconds=map_seconds,
                                       decode_seconds=time.perf_counter() - ts, outputs=outputs,
                                       arms={key: index[t] for key, t in selected.items()})
        record.update(seconds=time.perf_counter() - started, peak_bytes=torch.cuda.max_memory_allocated())
        tmp = dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(record) + '\n')
        tmp.replace(dest)
        print(f"{i + 1}/{len(m['examples'])} {e['question_id']} {record['seconds']:.1f}s", flush=True)


if __name__ == '__main__':
    main()
