"""One GPU per PBS job. Atomic records allow resuming at image boundaries."""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from transformers.cache_utils import DynamicCache
from design import HERE, ROOT, FULL, WINDOWS, LAYERS, ORDER, choices, read, simple_paths

import model as wm
sys.path.insert(0, str(HERE.parent / 'measurement_validity'))
from engine import Engine


def maps_for_sets(model, ex, layer, paths, sets, batch_size, *, include_first_case=False):
    """Score in equal-length batches. The first pass uses only prompt embeddings."""
    initials = sorted({path[0] for path in paths})
    first_case = []

    def score(path):
        target = torch.tensor(path, device='cuda')
        emb = torch.cat([ex.embeds, model.model.embed_tokens(target[:-1])[None]], dim=1)
        pos = torch.arange(emb.shape[1], device='cuda')[None]
        h = wm._run_layers(model.model.layers[:layer], emb, pos)
        scores = []
        for start in range(0, len(sets), batch_size):
            chunk = sets[start:start+batch_size]
            keep = torch.tensor([list(range(35))+[35+t for t in s]+list(range(611, emb.shape[1])) for s in chunk],device='cuda')
            hb = wm._run_layers(model.model.layers[layer:], h[0][keep], pos[0][keep])
            logits = model.lm_head(model.model.norm(hb[:, -len(path):])).float()
            if len(path) == 1:
                probs = logits[:,0].softmax(-1)
                scores.extend(probs[:,target[0]].tolist())
                if include_first_case:
                    first_case.extend(probs[:,initials].double().sum(1).tolist())
            else:
                lp = logits.log_softmax(-1).gather(-1,target.view(1,-1,1).expand(len(chunk),-1,1))
                scores.extend(lp.double().sum(1).flatten().tolist())
        return scores
    first = score(ex.reference_ids[:1])
    simple = np.logaddexp.reduce([score(path) for path in paths],axis=0).tolist()
    result = dict(first=first, simple=simple)
    if include_first_case:
        result["first_case"] = first_case
    return result


def generate(engine, tokenizer, ex, layer, tokens):
    clock = DynamicCache()
    pos = ex.positions[:,:ex.n]
    logits = engine.forward(ex.embeds,pos,layer,tokens,cache=clock)
    ids = []
    for step in range(128):
        token = int(logits[0,0].argmax())
        ids.append(token)
        if token == tokenizer.eos_token_id or step == 127:
            break
        h = engine.model.model.embed_tokens(torch.tensor([[token]],device='cuda'))
        logits = engine.forward(h,pos[:,-1:]+step+1,layer,tokens,cache=clock,prefill=False)
    return dict(tokens=tokens, ids=ids, text=tokenizer.decode(ids, skip_special_tokens=True).strip())


def upstream_checks(model, ex, layer, maps, selected):
    """Compare native singleton logits, then exercise the vendored argsort and capture its actual IDs."""
    import llava.model.language_model.modeling_llama_self as upstream
    cfg = model.model.config
    base = dict(K=layer,image_token_start_index=35,image_token_length=576,max_num_trunction=72)
    errors = []
    for w in (0,66,143):
        x,y = wm.upstream_xy(w) if hasattr(wm,'upstream_xy') else (w%12+1,w//12+1)
        with patch.dict(os.environ,dict(SIZE='2',X=str(x),Y=str(y))), patch.object(cfg,'pruned_config',base):
            logit = model(inputs_embeds=ex.embeds,position_ids=ex.positions[:,:ex.n],use_cache=False).logits[0,-1].float()
        errors.append(abs(float(logit.softmax(-1)[ex.reference_ids[0]])-maps['first'][w]))
    assert max(errors) <= .005, errors

    # Feed the native implementation the same map via its expected logits-file API.
    # Two-class logits recover each stored probability; check IDs and cutoff ties separately.
    def validate(values, budget, wanted):
        def load_logits(name):
            parts = Path(name).parts
            x, y = int(parts[-3][2:]), int(parts[-2][2:])
            p = max(float(values[12*(y-1)+x-1]), 1e-35)
            return np.array([[np.log(p),np.log1p(-min(p,1-1e-12))]],dtype=np.float32)
        capture = []
        def hook(module,args,kwargs):
            capture.extend(i-35 for i in kwargs['position_ids'][0].tolist() if 35<=i<611)
        h = model.model.layers[layer].register_forward_pre_hook(hook,with_kwargs=True)
        try:
            with patch.dict(os.environ,dict(DATASET='pilot')), patch.object(cfg,'pruned_config',dict(base,max_num_trunction=budget)), patch.object(upstream,'id_sample',0), patch.object(upstream,'gt_labels',[0],create=True), patch.object(np,'load',load_logits):
                model(inputs_embeds=ex.embeds,position_ids=ex.positions[:,:ex.n],use_cache=False)
        finally:
            h.remove()
        assert capture == list(wanted), (budget,capture,wanted)
    from design import ranking
    # Rank-preserving encoding keeps close but distinct FP32 values away from extra softmax rounding ties.
    unique, ranks = np.unique(maps['first'][:144],return_inverse=True)
    proxy = (ranks+1)/(len(unique)+1)
    for b in (4,72,144):
        validate(proxy,b,selected[f'{b}/first'])
    tied = np.full(144,.25)
    validate(tied,72,sorted(ranking(tied)[:72]))
    return errors


@torch.inference_mode()
def main():
    p = argparse.ArgumentParser()
    p.add_argument('manifest',type=Path); p.add_argument('out',type=Path)
    p.add_argument('--start',type=int,default=0); p.add_argument('--stop',type=int)
    a = p.parse_args()
    m = read(a.manifest)
    a.out.mkdir(parents=True,exist_ok=True)
    fingerprint = hashlib.sha256(a.manifest.read_bytes()).hexdigest()
    tokenizer,model,processor,_ = wm.load()
    from llava.conversation import conv_templates
    from llava.eval.m4c_evaluator import TextVQAAccuracyEvaluator
    evaluator = TextVQAAccuracyEvaluator()
    engine = Engine(model)
    for i,e in enumerate(m['examples'][a.start:a.stop],a.start):
        dest = a.out/f"{e['question_id']}.json"
        if dest.exists():
            assert read(dest)['manifest_sha256'] == fingerprint
            continue
        started = time.perf_counter()
        conv = conv_templates['vicuna_v1'].copy()
        conv.append_message(conv.roles[0],'<image>\n'+e['prompt']); conv.append_message(conv.roles[1],None)
        ex = wm.prepare_example(tokenizer,model,processor,dict(e,reference_ids=e['reference_token_ids'],rendered_prompt=conv.get_prompt()),(ROOT/e['image_path']).parent)
        paths = simple_paths(e)
        assert paths and all(len(path)>1 and path[-1]==tokenizer.eos_token_id for path in paths)
        entry = dict(question_id=e['question_id'],image_id=e['image_id'],manifest_sha256=fingerprint,layers={})
        torch.cuda.reset_peak_memory_stats()
        for k in LAYERS:
            ts = time.perf_counter()
            size = max(1,min(48,12000//(ex.n-576+max(map(len,paths))+4)))
            maps = maps_for_sets(model,ex,k,paths,WINDOWS,size)
            empty = maps_for_sets(model,ex,k,paths,[()],1)
            for key in empty:
                maps[key].extend(empty[key])
            anchor = None
            if k == 0:
                ordered = sorted(e['groups'],key=lambda g:(ORDER[g['kind']],g['repeat']))
                anchor = maps_for_sets(model,ex,k,paths,[g['tokens'] for g in ordered],1)
            selected = choices(e,maps,anchor,k)
            checks = upstream_checks(model,ex,k,maps,selected) if m.get('stage')=='pilot' and i<2 else []
            ms = time.perf_counter()-ts
            ts = time.perf_counter()
            outputs = []
            index = {}
            for tokens in dict.fromkeys(selected.values()):
                row = generate(engine,tokenizer,ex,k,tokens)
                row['score'] = evaluator.eval_pred_list([dict(pred_answer=row['text'],gt_answers=e['reference_answers'])])
                index[tokens] = len(outputs)
                outputs.append(row)
            entry['layers'][k] = dict(maps=maps,anchor=anchor,checks=checks,map_seconds=ms,
                decode_seconds=time.perf_counter()-ts,outputs=outputs,arms={key:index[t] for key,t in selected.items()})
        entry.update(seconds=time.perf_counter()-started,peak_bytes=torch.cuda.max_memory_allocated())
        tmp = dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(entry)+'\n'); tmp.replace(dest)
        print(f"Completed {i+1} {e['question_id']} in {entry['seconds']:.1f}s",flush=True)


if __name__ == '__main__':
    main()
