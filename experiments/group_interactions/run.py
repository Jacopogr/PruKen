"""Quartet interventions with all 16 subsets and explicit OCR prompt policy."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import random
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
os.environ.setdefault('HF_HOME',str(ROOT/'artifacts/hf-cache'))
sys.path.insert(0,str(ROOT/'third_party/information-horizon'))
from protocol import subsets, decompose, positions_to_keep, expected_prompt

class PrefixReady(Exception): pass

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=['probe','explore'],required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--manifest',type=Path,default=Path(__file__).with_name('manifest.json'))
    args=p.parse_args()
    assert os.environ.get('PBS_JOBID'),'PBS allocation required'
    for key in ['SAVE_NUM_LIST','PRUNED_LAYER_LIST','METHOD_PRE','PRUNE_STG','METHOD_LLM','SIZE','X','Y','DATASET']:
        os.environ.pop(key,None)
    manifest_path=args.manifest
    manifest=json.loads(manifest_path.read_text())
    ocr=manifest.get('ocr',False)
    assert isinstance(ocr,bool)
    args.output.mkdir(parents=True,exist_ok=False)
    def dump(name,obj): (args.output/name).write_text(json.dumps(obj,indent=2)+'\n')
    import numpy as np
    import torch
    from PIL import Image
    from llava.model.language_model.llava_llama import LlavaConfig
    from llava.model.builder import load_pretrained_model
    from llava.constants import IMAGE_TOKEN_INDEX
    from llava.conversation import conv_templates
    from llava.mm_utils import tokenizer_image_token,process_images
    random.seed(manifest['seed']);np.random.seed(manifest['seed']);torch.manual_seed(manifest['seed'])
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    torch.backends.cudnn.benchmark=False
    torch.backends.cudnn.deterministic=True
    assert torch.cuda.device_count()==1
    models=json.loads((ROOT/'artifacts/models.json').read_text())
    path=models['liuhaotian/llava-v1.5-7b']['path']
    cfg=LlavaConfig.from_pretrained(path);cfg.pruned_config=None
    cfg.mm_vision_tower=models['openai/clip-vit-large-patch14-336']['path']
    t=time.perf_counter()
    tokenizer,model,processor,_=load_pretrained_model(path,None,'llava-v1.5-7b',
        config=cfg,device_map='cuda:0',attn_implementation='flash_attention_2')
    model.eval();torch.cuda.synchronize();load_seconds=time.perf_counter()-t
    assert all(x.device.type=='cuda' for x in model.parameters())
    layers=model.model.layers
    examples=manifest['examples'][:5] if args.mode=='probe' else manifest['examples']
    boundaries=[0,24] if args.mode=='probe' else manifest['layers']
    dump('config.json',dict(mode=args.mode,pbs_job=os.environ['PBS_JOBID'],host=os.uname().nodename,
         manifest_sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest(),models=models,
         ocr=ocr,group_size=4,layers=boundaries,count=len(examples),load_seconds=load_seconds,position_policy=manifest['position_policy'],
         versions={x:importlib.metadata.version(x) for x in ['torch','transformers','flash-attn','numpy']},
         gpu=torch.cuda.get_device_name(0),cuda=torch.version.cuda,precision='FP16; no quantization; FP32 softmax',
         tolerances=dict(logits_max_abs=0.0625,target_probability_abs=0.002),thresholds=manifest['thresholds']))
    validations=[];stats=[];total=0;group_count=0
    with (args.output/'conditions.jsonl').open('w') as condition_file,(args.output/'groups.jsonl').open('w') as group_file:
      with torch.inference_mode():
        for example in examples:
          assert example['prompt']==expected_prompt(example,ocr)
          image_path=ROOT/'artifacts/textvqa200/images'/(example['image_id']+'.jpg')
          assert hashlib.sha256(image_path.read_bytes()).hexdigest()==example['image_sha256']
          conv=conv_templates['vicuna_v1'].copy()
          conv.append_message(conv.roles[0],'<image>\n'+example['prompt']);conv.append_message(conv.roles[1],None)
          prompt=conv.get_prompt()
          ids=tokenizer_image_token(prompt,tokenizer,IMAGE_TOKEN_INDEX,return_tensors='pt').unsqueeze(0).cuda()
          offset=(ids[0]==IMAGE_TOKEN_INDEX).nonzero().flatten().tolist()
          assert offset==[35] and model.get_vision_tower().num_patches==576
          with Image.open(image_path) as im:
            im=im.convert('RGB');size=im.size
            pixels=process_images([im],processor,model.config).to(device='cuda',dtype=torch.float16)
          prepared=model.prepare_inputs_labels_for_multimodal(ids,None,None,None,None,pixels,image_sizes=[size])
          embeds=prepared[4]
          assert embeds.shape[1]==ids.shape[1]-1+576
          positions=torch.arange(embeds.shape[1],device='cuda').unsqueeze(0)
          target_ids=tokenizer.encode(example['target_answer'],add_special_tokens=False)
          assert target_ids
          target=target_ids[0]
          groups=example['groups'] if args.mode=='explore' else [next(g for g in example['groups'] if g['kind']==kind) for kind in manifest.get('probe_kinds',['local_2x2','separated'])]
          assert ('Reference OCR token:' in prompt)==ocr
          def ordinary():
            return model(inputs_embeds=embeds,position_ids=positions,use_cache=False,return_dict=True).logits[:,-1,:]
          reference=ordinary()
          reference_p=torch.softmax(reference.float(),dim=-1)[0,target].item()
          def close(actual,expected,label):
            err=(actual.float()-expected.float()).abs().max().item()
            pdiff=abs(torch.softmax(actual.float(),dim=-1)[0,target].item()-torch.softmax(expected.float(),dim=-1)[0,target].item())
            assert err<=.0625 and pdiff<=.002,(label,err,pdiff)
            return dict(check=label,max_abs_logit_error=err,target_probability_error=pdiff)
          for k in boundaries:
            captured={}
            def capture(module,inputs,kwargs):
                captured['h']=inputs[0].clone()
                assert kwargs['attention_mask'] is None
                captured['pos']=kwargs['position_ids'].clone()
                raise PrefixReady()
            handle=layers[k].register_forward_pre_hook(capture,with_kwargs=True)
            torch.cuda.synchronize();t=time.perf_counter()
            try: ordinary()
            except PrefixReady: pass
            finally: handle.remove()
            torch.cuda.synchronize();prefix_seconds=time.perf_counter()-t
            assert captured['h'].shape[1]==embeds.shape[1]
            assert torch.equal(captured['pos'],positions)
            def suffix(selected):
                keep=torch.tensor(positions_to_keep(embeds.shape[1],35,576,selected),device='cuda')
                h=captured['h'][:,keep,:].clone()
                pos=positions[:,keep]
                for layer in layers[k:]:
                    assert h.shape[1]==len(keep)
                    h=layer(h,attention_mask=None,position_ids=pos,past_key_value=None,
                            output_attentions=False,use_cache=False)[0]
                return model.lm_head(model.model.norm(h)).float()[:,-1,:]
            # Suffix warm-up is excluded from condition latency/peak resets.
            full_logits=suffix(list(range(576)));torch.cuda.synchronize()
            checks=[close(full_logits,reference,'full_suffix_matches_unmodified')]
            if args.mode=='probe':
                # Independent, uncached forward: prehooks slice at k, then carry
                # original sliced positions to every subsequent decoder layer.
                # Validate every subset size against independent full-prefix execution.
                for size_check in range(5):
                    chosen=groups[0]['tokens'][:size_check]
                    keep=torch.tensor(positions_to_keep(embeds.shape[1],35,576,chosen),device='cuda')
                    def intervene(index):
                        def pre(module,inputs,kwargs):
                            h=inputs[0][:,keep,:] if index==k else inputs[0]
                            kwargs=dict(kwargs,position_ids=positions[:,keep],attention_mask=None)
                            return (h,)+inputs[1:],kwargs
                        return pre
                    hs=[layers[index].register_forward_pre_hook(intervene(index),with_kwargs=True) for index in range(k,32)]
                    try: uncached=ordinary()
                    finally:
                        for h in hs:h.remove()
                    cached=suffix(chosen)
                    checks.append(close(cached,uncached,f'size_{size_check}_cached_matches_uncached'))
                checks.append(close(suffix(chosen),cached,'repeat_identical_quartet'))
            validations.append(dict(question_id=example['question_id'],layer=k,checks=checks))
            values={}
            coalitions=[[],list(range(576))]+[list(ss) for g in groups for ss in subsets(g['tokens'])]
            for selected in coalitions:
                key=tuple(selected)
                if key in values:continue
                torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats();t=time.perf_counter()
                logits=suffix(selected);torch.cuda.synchronize();elapsed=time.perf_counter()-t
                probs=torch.softmax(logits.float(),dim=-1)[0]
                logprobs=torch.log_softmax(logits.float(),dim=-1)[0]
                prob=probs[target].item();lp=logprobs[target].item()
                assert np.isfinite(lp)
                values[key]=(prob,lp)
                record=dict(question_id=example['question_id'],image_id=example['image_id'],layer=k,
                    kept_visual_tokens=selected,target_answer=example['target_answer'],target_token_ids=target_ids,
                    target_token_id=target,probability=prob,log_probability=lp,argmax_token_id=int(probs.argmax()),
                    entropy=float(-(probs*logprobs).sum()),seconds=elapsed,prefix_seconds=prefix_seconds,
                    peak_allocated_bytes=torch.cuda.max_memory_allocated(),visual_offset=35,
                    sequence_length=embeds.shape[1]-576+len(selected),rendered_prompt=prompt)
                condition_file.write(json.dumps(record)+'\n');total+=1
            for group in groups:
                tokens=group['tokens']
                fs={ss:values[ss][0] for ss in subsets(tokens)}
                ls={ss:values[ss][1] for ss in subsets(tokens)}
                d=decompose(tokens,fs,manifest['thresholds'])
                log4=sum((-1)**(4-len(ss))*ls[ss] for ss in subsets(tokens))
                record=dict(question_id=example['question_id'],image_id=example['image_id'],layer=k,
                    kind=group['kind'],tokens=tokens,**d,log_probability_four_way=log4,
                    empty_probability=values[()][0],full_probability=reference_p)
                group_file.write(json.dumps(record)+'\n');group_count+=1
            condition_file.flush();group_file.flush()
            dump('validations.json',validations)
            stats.append(dict(question_id=example['question_id'],layer=k,prefix_seconds=prefix_seconds,conditions=len(values)))
            dump('progress.json',dict(completed=stats,conditions=total,groups=group_count))
            print(f'Completed question {example["question_id"]} layer {k}, {total} conditions',flush=True)
    dump('complete.json',dict(status='passed',mode=args.mode,examples=len(examples),layers=boundaries,
         conditions=total,groups=group_count,validated_full_suffixes=len(validations)))

if __name__=='__main__':main()
