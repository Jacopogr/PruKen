"""Compare three annotation-based rankings from the same window interventions."""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'criterion_budget'))
from run import wm, Engine, maps_for_sets, generate
from design import ROOT, WINDOWS, read, ranking, simple_paths


@torch.inference_mode()
def measure(stage, directory):
    manifest = HERE / ('checks.json' if stage == 'checks' else 'input.json')
    data = read(manifest)
    fingerprint = hashlib.sha256(manifest.read_bytes()).hexdigest()
    directory.mkdir(parents=True, exist_ok=True)
    tokenizer, model, processor, _ = wm.load()
    from llava.conversation import conv_templates
    from llava.eval.m4c_evaluator import TextVQAAccuracyEvaluator
    evaluator = TextVQAAccuracyEvaluator()
    engine = Engine(model)
    for i, entry in enumerate(data['examples']):
        q = entry['question_id']
        path = directory / f'{q}.json'
        if path.exists():
            assert read(path)['manifest_sha256'] == fingerprint
            continue
        start = time.perf_counter()
        conversation = conv_templates['vicuna_v1'].copy()
        conversation.append_message(conversation.roles[0], '<image>\n'+entry['prompt'])
        conversation.append_message(conversation.roles[1], None)
        example = dict(entry, rendered_prompt=conversation.get_prompt(), reference_ids=entry['reference_token_ids'])
        ex = wm.prepare_example(tokenizer, model, processor, example, (ROOT/entry['image_path']).parent)
        paths = simple_paths(entry)
        initials = sorted({p[0] for p in paths})
        assert len(initials) in (1,2) and ex.reference_ids[0] in initials
        size = max(1,min(48,12000//(ex.n-576+max(map(len,paths))+4)))
        maps = maps_for_sets(model, ex, 3, paths, WINDOWS, size, include_first_case=True)
        first, first_case = np.array(maps['first']), np.array(maps['first_case'])
        assert np.all(first <= first_case) and np.all(first_case <= 1+1e-6)
        if len(initials)==1:
            assert np.array_equal(first,first_case)
        selected = {k:tuple(sorted(ranking(v)[:72])) for k,v in maps.items()}
        outputs = {}
        for tokens in dict.fromkeys(selected.values()):
            r = generate(engine, tokenizer, ex, 3, tokens)
            r['score'] = evaluator.eval_pred_list([dict(pred_answer=r['text'],gt_answers=entry['reference_answers'])])
            outputs[tokens] = r
        if stage == 'checks':
            old = read(ROOT/'artifacts/criterion-budget/main'/f'{q}.json')['layers']['3']
            for key in ('first','simple'):
                expected = old['outputs'][old['arms']['72/'+key]]
                actual = outputs[selected[key]]
                assert tuple(expected['tokens']) == selected[key] and expected['ids'] == actual['ids'] and expected['score'] == actual['score'], (q,key)
            for w in (0,143):
                logits=engine.forward(ex.embeds,ex.positions[:,:ex.n],3,WINDOWS[w])
                wanted = logits[0,0].softmax(-1)[initials].double().sum().item()
                assert abs(wanted-first_case[w]) <= .005,(q,w,wanted,first_case[w])
        row = dict(question=q,image=entry['image_id'],manifest_sha256=fingerprint,initial_ids=initials,
                   maps=maps,arms={k:outputs[s] for k,s in selected.items()},seconds=time.perf_counter()-start)
        tmp=path.with_suffix('.tmp')
        tmp.write_text(json.dumps(row)+'\n')
        tmp.replace(path)
        print(f'Completed {stage} {i+1}/{len(data["examples"])} in {row["seconds"]:.1f}s',flush=True)


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['checks','main'])
    parser.add_argument('directory',type=Path)
    args=parser.parse_args()
    measure(args.stage,args.directory)
