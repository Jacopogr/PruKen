"""Distil K3 rankings and run selection inside the actual inference prefill."""
import argparse
import json
from pathlib import Path
import random
import sys
import time

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from run import Engine, generate, maps_for_sets, wm
from design import FULL, ROOT, WINDOWS, simple_paths
from study import cohorts, random_mask, SEEDS, TEACHERS, top


class Selector(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.visual = nn.Linear(width, 32)
        self.question = nn.Linear(width, 32)
        self.readout = nn.Sequential(nn.Linear(66, 32), nn.GELU(), nn.Linear(32, 1))
        xy = torch.linspace(-1, 1, 12)
        self.register_buffer("coords", torch.cartesian_prod(xy, xy))

    def forward(self, visual, question):
        v = self.visual(visual.float())
        q = self.question(question.float()).unsqueeze(1)
        coords = self.coords.expand(v.shape[0], -1, -1)
        return self.readout(torch.cat([v, v*q, coords], dim=-1)).squeeze(-1)


@torch.inference_mode()
def prepare(e, tokenizer, model, processor, references=None):
    # Only the separate, post-prediction teacher audit passes reference IDs.
    from llava.conversation import conv_templates
    from llava.mm_utils import tokenizer_image_token
    conv = conv_templates["vicuna_v1"].copy()
    conv.append_message(conv.roles[0], "<image>\n" + e["prompt"])
    conv.append_message(conv.roles[1], None)
    prompt = conv.get_prompt()
    public = {k:e[k] for k in ("question_id","prompt","image_id","image_sha256")}
    public.update(rendered_prompt=prompt, reference_ids=[tokenizer.eos_token_id] if references is None else references)
    ex = wm.prepare_example(tokenizer, model, processor, public, (ROOT/e["image_path"]).parent)
    prefix = prompt.split("<image>\n",1)[0] + "<image>\n"
    question = e["prompt"].split("\n",1)[0]
    start = len(tokenizer_image_token(prefix, tokenizer))
    end_ids = tokenizer_image_token(prefix+question, tokenizer)
    assert ex.ids[0,:len(end_ids)].tolist() == end_ids and start < len(end_ids)
    return ex, slice(start+575, len(end_ids)+575)


def features(h, span):
    windows = h[0,35:611].reshape(12,2,12,2,-1).float().mean(dim=(1,3)).reshape(144,-1)
    q = h[0,span].float().mean(0)
    scale = windows.shape[-1] ** .5
    return (F.normalize(windows,dim=-1)*scale).half(), (F.normalize(q,dim=0)*scale).half()


@torch.inference_mode()
def extract(training, tokenizer, model, processor):
    visuals, questions = [], []
    for i,(e,_) in enumerate(training,1):
        ex, span = prepare(e, tokenizer, model, processor)
        h = wm._run_layers(model.model.layers[:3], ex.embeds, ex.positions[:,:ex.n])
        v,q = features(h, span)
        visuals.append(v.cpu())
        questions.append(q.cpu())
        if i % 100 == 0 or i == len(training):
            print(f"Training features {i}/{len(training)}",flush=True)
    return visuals,questions


def fit(training, tokenizer, model, processor, out):
    visuals,questions = extract(training, tokenizer, model, processor)
    x,q = torch.stack(visuals).cuda(), torch.stack(questions).cuda()
    labels = torch.tensor(np.stack([y for _,y in training]), device="cuda")
    models = {}
    for seed in SEEDS:
        for j,teacher in enumerate(TEACHERS):
            torch.manual_seed(seed)
            ranker = Selector(x.shape[-1]).cuda()
            opt = torch.optim.AdamW(ranker.parameters(),lr=.0005,weight_decay=.01)
            rng = torch.Generator().manual_seed(seed)
            losses = []
            for epoch in range(20):
                total = 0.
                for idx in torch.randperm(len(training),generator=rng).split(16):
                    batch = idx.cuda()
                    pred = ranker(x[batch],q[batch])
                    loss = F.mse_loss(pred,labels[batch,j,:])
                    opt.zero_grad(set_to_none=True)
                    loss.backward()
                    opt.step()
                    total += loss.detach().item()*len(idx)
                losses.append(total/len(training))
            assert np.isfinite(losses).all()
            name = f"{teacher}{seed}"
            models[name] = ranker.eval()
            torch.save(dict(state=ranker.state_dict(),losses=losses,seed=seed,teacher=teacher),out/f"{name}.pt")
            print(f"Fit {name}, final training MSE {losses[-1]:.4f}",flush=True)
    return models


@torch.inference_mode()
def execute_arm(name, ex, span, qid, models, engine, tokenizer):
    tokens, predicted = [], []
    handle = None
    if name in models:
        # Mutate the list before Engine enters block 3. Subsequent decoding
        # steps retain each layer's prefill cache and require no new scores.
        def select(module, inputs, output):
            if tokens:
                return
            h = output[0]
            assert h.shape[1] == ex.n
            v,q = features(h, span)
            predicted.extend(models[name](v[None],q[None])[0].tolist())
            tokens.extend(top(predicted))
        handle = engine.model.model.layers[2].register_forward_hook(select)
    elif name == "DivPrune":
        chosen,_ = engine.model.DivPrune(ex.embeds[0,35:611],576,num_save=72)
        tokens = sorted(chosen.tolist())
    elif name == "full":
        tokens = list(FULL)
    else:
        assert name.startswith("random")
        tokens = random_mask(qid,int(name[-1]))
    try:
        answer = generate(engine,tokenizer,ex,3,tokens)
    finally:
        if handle is not None:
            handle.remove()
    assert len(tokens) == len(set(tokens)) == (576 if name=="full" else 72)
    return dict(answer=answer, ranking=predicted)


def write_record(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value) + "\n")
    tmp.replace(path)


def main(directory):
    training,test = cohorts()
    tokenizer, model, processor, _ = wm.load()
    engine = Engine(model)
    models = fit(training,tokenizer,model,processor,directory)
    policies = list(models) + ["random0","random1","random2","DivPrune","full"]
    # Outcome-independent warmup and audit of online versus explicit selection.
    with torch.inference_mode():
        e = training[0][0]
        ex,span = prepare(e,tokenizer,model,processor)
        h = wm._run_layers(model.model.layers[:3],ex.embeds,ex.positions[:,:ex.n])
        v,q = features(h,span)
        for name in policies:
            result = execute_arm(name,ex,span,e["question_id"],models,engine,tokenizer)
            if name in models:
                explicit = top(models[name](v[None],q[None])[0].tolist())
                assert explicit == result["answer"]["tokens"]
                check = generate(engine,tokenizer,ex,3,explicit)
                assert check == result["answer"]
    predictions = directory/"predictions"
    predictions.mkdir()
    for i,e in enumerate(test,1):
        qid = e["question_id"]
        torch.cuda.synchronize()
        start = time.perf_counter()
        ex,span = prepare(e,tokenizer,model,processor)
        torch.cuda.synchronize()
        setup = time.perf_counter()-start
        arms = {}
        order = random.Random(f"latency:{qid}").sample(policies,len(policies))
        for name in order:
            start = time.perf_counter()
            result = execute_arm(name,ex,span,qid,models,engine,tokenizer)
            torch.cuda.synchronize()
            arms[name] = dict(**result, policy_decode_seconds=time.perf_counter()-start)
        write_record(predictions/f"{qid}.json",dict(question=qid,image=e["image_id"],setup_seconds=setup,arms=arms))
        if i%20==0 or i==1: print(f"Predicted {i}/{len(test)}",flush=True)
    teachers = directory/"teachers"
    teachers.mkdir()
    with torch.inference_mode():
        for i,e in enumerate(test,1):
            ex,_ = prepare(e,tokenizer,model,processor,references=e["reference_token_ids"])
            paths = simple_paths(e)
            size = max(1,min(48,12000//(ex.n-576+max(map(len,paths))+4)))
            vals = maps_for_sets(model,ex,3,paths,WINDOWS,size,include_first_case=True)
            write_record(teachers/f"{e['question_id']}.json",dict(B=vals["first_case"],C=vals["simple"]))
            if i%50==0: print(f"Audited teacher maps {i}/{len(test)}",flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory",type=Path)
    main(cli.parse_args().directory)
