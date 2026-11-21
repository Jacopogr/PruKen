"""Sequence validity calibration: teacher forcing and greedy intervention decoding."""
import argparse
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
os.environ.setdefault('HF_HOME',str(ROOT/'artifacts/hf-cache'))
sys.path.insert(0,str(ROOT/'third_party/information-horizon'))
from protocol import retained_conditions,sequence_scores,KINDS
from engine import Engine


def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['probe','calibration','precision'],required=True)
    p.add_argument('--dtype',choices=['fp16','fp32'],default='fp16')
    p.add_argument('--backend',choices=['flash_attention_2','eager'],default='flash_attention_2')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--manifest',type=Path,default=Path(__file__).with_name('manifest.json'))
    args=p.parse_args();assert os.environ.get('PBS_JOBID')
    assert args.dtype!='fp32' or args.backend=='eager'
    for key in ['SAVE_NUM_LIST','PRUNED_LAYER_LIST','METHOD_PRE','PRUNE_STG','METHOD_LLM','SIZE','X','Y','DATASET']:
        os.environ.pop(key,None)
    args.output.mkdir(parents=True,exist_ok=False)
    def dump(name,x):(args.output/name).write_text(json.dumps(x,indent=2)+'\n')
    import torch
    from PIL import Image
    from transformers.cache_utils import DynamicCache
    from llava.model.language_model.llava_llama import LlavaConfig
    from llava.model.builder import load_pretrained_model
    from llava.constants import IMAGE_TOKEN_INDEX
    from llava.conversation import conv_templates
    from llava.mm_utils import tokenizer_image_token,process_images
    from llava.eval.m4c_evaluator import TextVQAAccuracyEvaluator
    manifest_path=args.manifest;m=json.loads(manifest_path.read_text())
    variants_enabled=m.get('variants',False)
    strict_variant_probability=args.dtype=='fp32' or m.get('strict_variant_probability',True)
    if variants_enabled:
        sys.path.insert(0,str(ROOT/'experiments/measurement_confirmation'))
        from variants import summarize as summarize_variants
    torch.manual_seed(m['seed']);torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False;torch.backends.cudnn.benchmark=False
    assert torch.cuda.device_count()==1
    dtype=torch.float32 if args.dtype=='fp32' else torch.float16
    models=json.loads((ROOT/'artifacts/models.json').read_text());path=models['liuhaotian/llava-v1.5-7b']['path']
    cfg=LlavaConfig.from_pretrained(path);cfg.pruned_config=None
    cfg.mm_vision_tower=models['openai/clip-vit-large-patch14-336']['path']
    started=time.perf_counter()
    tokenizer,model,processor,_=load_pretrained_model(path,None,'llava-v1.5-7b',config=cfg,
        device_map='cuda:0',attn_implementation=args.backend)
    if args.dtype=='fp32':model.float()
    model.eval();torch.cuda.synchronize();load_seconds=time.perf_counter()-started
    engine=Engine(model);evaluator=TextVQAAccuracyEvaluator()
    if args.mode=='calibration':examples=m['examples']+m['diagnostic_examples'];boundaries=m['layers']
    else:examples=m['examples'][:(5 if args.mode=='probe' else 2)];boundaries=[0,24]
    dump('config.json',dict(mode=args.mode,dtype=args.dtype,backend=args.backend,models=models,
        manifest_sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest(),pbs_job=os.environ['PBS_JOBID'],
        host=os.uname().nodename,gpu=torch.cuda.get_device_name(0),cuda=torch.version.cuda,
        versions={x:importlib.metadata.version(x) for x in ['torch','transformers','flash-attn']},
        load_seconds=load_seconds,ocr=True,quantization=False,layers=boundaries,variants=variants_enabled,
        variant_scope=m.get('variant_scope'),variant_all_coalitions=m.get('variant_all_coalitions',False),
        strict_variant_probability=strict_variant_probability,
        question_ids=[e['question_id'] for e in examples],max_new_tokens=m['max_new_tokens'],
        primary='Official first target token',appendix12_exact_replication=False,
        free_running_metric='Reference-token probability along generated prefix, averaged only over covered reference positions; coverage reported. Not claimed as exact Appendix 12 replication.',
        teacher_forcing='Prompt + reference[:-1], causal intervention at boundary; no unpruned answer-prefix cache; EOS excluded from likelihood',
        tolerances=dict(max_abs_logit=.001 if args.dtype=='fp32' else .0625,max_abs_target_probability=.00002 if args.dtype=='fp32' else .002),
        numerical_policy='FP16 cache-vs-parallel probability differences are recorded as sensitivity diagnostics, not required <=0.002; logit bound retained. FP32 cache-vs-parallel requires both strict bounds. Primary uses prompt-prefill logits, not parallel teacher first position.'))
    validations=[];total=0;expected=0;progress=[]
    def close(actual,wanted,label,targets=None,strict_probability=True):
        error=(actual-wanted).abs().max().item()
        if targets is None:prob=0.
        else:
            ta=torch.tensor(targets,device='cuda').view(1,-1,1)
            prob=(actual.softmax(-1).gather(-1,ta)-wanted.softmax(-1).gather(-1,ta)).abs().max().item()
        logit_tol=.001 if args.dtype=='fp32' else .0625
        prob_tol=.00002 if args.dtype=='fp32' else .002
        assert error<=logit_tol and math.isfinite(prob) and (prob<=prob_tol or not strict_probability),(label,error,prob)
        return dict(check=label,max_abs_logit_error=error,max_abs_target_probability_error=prob,
                    strict_probability=strict_probability,probability_within_tolerance=prob<=prob_tol)
    with (args.output/'conditions.jsonl').open('w') as output,torch.inference_mode():
      for e in examples:
        conv=conv_templates['vicuna_v1'].copy();conv.append_message(conv.roles[0],'<image>\n'+e['prompt']);conv.append_message(conv.roles[1],None)
        prompt=conv.get_prompt();ids=tokenizer_image_token(prompt,tokenizer,IMAGE_TOKEN_INDEX,return_tensors='pt').unsqueeze(0).cuda()
        assert (ids[0]==IMAGE_TOKEN_INDEX).nonzero().flatten().tolist()==[35]
        image=ROOT/e['image_path'] if 'image_path' in e else ROOT/'artifacts/textvqa200/images'/(e['image_id']+'.jpg')
        assert hashlib.sha256(image.read_bytes()).hexdigest()==e['image_sha256']
        with Image.open(image) as im:
            size=im.size;pixels=process_images([im.convert('RGB')],processor,model.config).to('cuda',dtype)
        embeds=model.prepare_inputs_labels_for_multimodal(ids,None,None,None,None,pixels,image_sizes=[size])[4]
        reference=tokenizer.encode(e['target_answer'],add_special_tokens=False)
        assert reference==e['reference_token_ids'] and reference
        n=embeds.shape[1];T=len(reference);target=torch.tensor(reference,device='cuda')
        continuation=model.model.embed_tokens(target[:-1].unsqueeze(0))
        teacher_input=torch.cat([embeds,continuation],dim=1)
        teacher_pos=torch.arange(teacher_input.shape[1],device='cuda').unsqueeze(0)
        prompt_pos=torch.arange(n,device='cuda').unsqueeze(0)
        groups=e['groups']
        if args.mode=='probe':groups=[next(g for g in groups if g['kind']==kind) for kind in KINDS]
        if args.mode=='precision':groups=[next(g for g in groups if g['kind']=='question_top')]
        for boundary in boundaries:
            chosen_sets=retained_conditions(e,m,groups,boundary)
            expected+=len(chosen_sets)
            checks=[]
            ordinary=model(inputs_embeds=teacher_input,position_ids=teacher_pos,use_cache=False,return_dict=True).logits[:,-T:,:].float()
            manual=engine.forward(teacher_input,teacher_pos,boundary,list(range(576)),last=T)
            checks.append(close(manual,ordinary,'full_sequence_matches_unmodified',reference))
            if args.mode in ['probe','precision']:
                for size_check in range(5):
                    selected=groups[0]['tokens'][:size_check]
                    with engine.intervention(teacher_pos,boundary,selected):
                        independent=model(inputs_embeds=teacher_input,position_ids=teacher_pos,use_cache=False,return_dict=True).logits[:,-T:,:].float()
                    parallel=engine.forward(teacher_input,teacher_pos,boundary,selected,last=T)
                    checks.append(close(parallel,independent,f'size{size_check}_parallel_vs_independent',reference))
                    cache=DynamicCache();cached=engine.forward(embeds,prompt_pos,boundary,selected,cache=cache)
                    for j in range(min(T,3)):
                        checks.append(close(cached,parallel[:,j:j+1],f'size{size_check}_cached_teacher_step{j}',[reference[j]],strict_probability=args.dtype=='fp32'))
                        token=model.model.embed_tokens(target[j:j+1].view(1,1))
                        cached=engine.forward(token,torch.tensor([[n+j]],device='cuda'),boundary,selected,cache=cache,prefill=False)
                    del cache
                    if args.mode=='probe' and size_check in [0,4]:
                        cache=DynamicCache();cached=engine.forward(embeds,prompt_pos,boundary,selected,cache=cache)
                        generated_probe=[]
                        for step in range(3):
                            extra=model.model.embed_tokens(torch.tensor([generated_probe],device='cuda',dtype=torch.long))
                            inp=torch.cat([embeds,extra],dim=1);pos=torch.arange(inp.shape[1],device='cuda').unsqueeze(0)
                            with engine.intervention(pos,boundary,selected):
                                independent=model(inputs_embeds=inp,position_ids=pos,use_cache=False,return_dict=True).logits[:,-1:,:].float()
                            checks.append(close(cached,independent,f'size{size_check}_greedy_cached_step{step}'))
                            token_id=int(cached[0,0].argmax())
                            assert token_id==int(independent[0,0].argmax()),'Greedy cache/reference mismatch'
                            generated_probe.append(token_id)
                            token=model.model.embed_tokens(torch.tensor([[token_id]],device='cuda'))
                            cached=engine.forward(token,torch.tensor([[n+step]],device='cuda'),boundary,selected,cache=cache,prefill=False)
                        del cache
            if m.get('window_probe') and boundary in (1, 8) and e in examples[:2]:
                sys.path.insert(0, str(ROOT/'experiments/window_interactions'))
                from upstream_check import check_windows
                checks.extend(check_windows(model, engine, embeds, prompt_pos, boundary, reference[0], close))
            validations.append(dict(question_id=e['question_id'],layer=boundary,checks=checks))
            # Explicit suffix/generation warm-up, excluded from recorded timings.
            warm=DynamicCache();engine.forward(embeds,prompt_pos,boundary,[],cache=warm);del warm
            for selected_tuple in chosen_sets:
                selected=list(selected_tuple)
                torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats();started=time.perf_counter()
                logits=engine.forward(teacher_input,teacher_pos,boundary,selected,last=T)
                logps=logits.log_softmax(-1)[0].gather(1,target[:,None]).flatten().tolist()
                torch.cuda.synchronize();teacher_seconds=time.perf_counter()-started
                generated=[];free=[];generation_seconds=0.;text=None;score=None;truncated=None;first_error=None
                primary_logp=logps[0]
                if args.mode!='precision':
                    started=time.perf_counter();cache=DynamicCache()
                    current=engine.forward(embeds,prompt_pos,boundary,selected,cache=cache)
                    primary_logp=current.log_softmax(-1)[0,0,reference[0]].item()
                    first_error=abs(math.exp(primary_logp)-math.exp(logps[0]))
                    for step in range(m['max_new_tokens']):
                        lp=current.log_softmax(-1)[0,0]
                        if step<T:free.append(lp[reference[step]].item())
                        token_id=int(current[0,0].argmax());generated.append(token_id)
                        if token_id==tokenizer.eos_token_id:break
                        if step+1==m['max_new_tokens']:break
                        token=model.model.embed_tokens(torch.tensor([[token_id]],device='cuda'))
                        current=engine.forward(token,torch.tensor([[n+step]],device='cuda'),boundary,selected,cache=cache,prefill=False)
                    del cache
                    text=tokenizer.decode(generated,skip_special_tokens=True).strip()
                    score=evaluator.eval_pred_list([dict(pred_answer=text,gt_answers=e['reference_answers'])])
                    truncated=generated[-1]!=tokenizer.eos_token_id
                    torch.cuda.synchronize();generation_seconds=time.perf_counter()-started
                else:
                    primary=engine.forward(embeds,prompt_pos,boundary,selected)
                    primary_logp=primary.log_softmax(-1)[0,0,reference[0]].item()
                    first_error=abs(math.exp(primary_logp)-math.exp(logps[0]))
                scores=sequence_scores(logps,reference)
                scores['first_probability']=math.exp(primary_logp)
                variant_rows=[];variant_seconds=0.;variant_scores={}
                if variants_enabled and (m.get('variant_all_coalitions',False) or len(selected) in [0,4,576]):
                    torch.cuda.synchronize();started=time.perf_counter()
                    for variant in e['answer_variants']:
                        variant_ids=tokenizer.encode(variant['text'],add_special_tokens=False)+[tokenizer.eos_token_id]
                        assert variant_ids==variant['token_ids'] and len(variant_ids)>1
                        vt=torch.tensor(variant_ids,device='cuda');V=len(variant_ids)
                        vinp=torch.cat([embeds,model.model.embed_tokens(vt[:-1].unsqueeze(0))],dim=1)
                        vpos=torch.arange(vinp.shape[1],device='cuda').unsqueeze(0)
                        vl=engine.forward(vinp,vpos,boundary,selected,last=V)
                        vp=vl.log_softmax(-1)[0].gather(1,vt[:,None]).flatten().tolist()
                        variant_rows.append(dict(**variant,logps=vp))
                        if (args.mode in ['probe','precision'] or m.get('validate_variant_subsets',False)) and variant is e['answer_variants'][0]:
                            with engine.intervention(vpos,boundary,selected):
                                independent=model(inputs_embeds=vinp,position_ids=vpos,use_cache=False,return_dict=True).logits[:,-V:,:].float()
                            checks.append(close(vl,independent,'variant_eos_parallel_vs_independent',variant_ids,
                                                strict_probability=strict_variant_probability))
                    torch.cuda.synchronize();variant_seconds=time.perf_counter()-started
                    variant_scores=summarize_variants(variant_rows)
                row=dict(question_id=e['question_id'],image_id=e['image_id'],initial_boundary=e['initial_boundary'],
                    diagnostic_only=e['diagnostic_only'],layer=boundary,kept_visual_tokens=selected,
                    target_answer=e['target_answer'],reference_token_ids=reference,reference_logps=logps,
                    **scores,primary_log_probability=primary_logp,teacher_first_probability=math.exp(logps[0]),
                    generated_token_ids=generated,generated_text=text,textvqa_score=score,
                    generation_truncated=truncated,free_running_reference_logps=free,free_running_reference_coverage=len(free)/T,
                    free_running_reference_mean_probability=sum(math.exp(v) for v in free)/len(free) if free else None,
                    first_prefill_vs_teacher_probability_error=first_error,
                    teacher_seconds=teacher_seconds,generation_seconds=generation_seconds,
                    peak_allocated_bytes=torch.cuda.max_memory_allocated(),rendered_prompt=prompt,visual_offset=35,
                    answer_variants=variant_rows,variant_seconds=variant_seconds,**variant_scores)
                output.write(json.dumps(row)+'\n');total+=1
            output.flush();dump('validations.json',validations)
            progress.append(dict(question_id=e['question_id'],layer=boundary,conditions=len(chosen_sets)))
            dump('progress.json',dict(conditions=total,completed=progress))
            print(f'Completed {e["question_id"]} layer {boundary}, {total} conditions',flush=True)
    assert total==expected
    dump('complete.json',dict(status='passed',conditions=total,examples=len(examples),layers=boundaries,mode=args.mode))


if __name__=='__main__':main()
