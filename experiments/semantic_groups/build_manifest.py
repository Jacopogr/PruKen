"""Question-attention candidates; FlashAttention inference remains unchanged."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
os.environ.setdefault('HF_HOME',str(ROOT/'artifacts/hf-cache'))
sys.path.insert(0,str(ROOT/'third_party/information-horizon'))
from policies import SEED,question_groups


class Captured(Exception):pass


def attention_scores(attn,h,pos,query_positions):
    import torch
    import torch.nn.functional as F
    from transformers.models.llama.modeling_llama import apply_rotary_pos_emb,repeat_kv
    n=h.shape[1];d=attn.head_dim
    q=attn.q_proj(h).view(1,n,attn.num_heads,d).transpose(1,2)
    k=attn.k_proj(h).view(1,n,attn.num_key_value_heads,d).transpose(1,2)
    v=attn.v_proj(h).view(1,n,attn.num_key_value_heads,d).transpose(1,2)
    cos,sin=attn.rotary_emb(v,seq_len=n)
    q,k=apply_rotary_pos_emb(q,k,cos,sin,pos)
    k=repeat_kv(k,attn.num_key_value_groups).float()
    v=repeat_kv(v,attn.num_key_value_groups).float()
    q=q[:,:,query_positions,:].float()
    allowed=torch.arange(n,device=h.device)[None,:]<=torch.tensor(query_positions,device=h.device)[:,None]
    mask=torch.zeros(allowed.shape,device=h.device).masked_fill(~allowed,float('-inf'))
    weights=torch.softmax(q@k.transpose(-1,-2)/(d**.5)+mask,dim=-1)
    assert weights.masked_select(~allowed[None,None,:,:]).abs().max().item()==0
    # Check the explicit attention computation against independent SDPA.
    explicit=weights@v
    reference=F.scaled_dot_product_attention(q,k,v,attn_mask=mask,dropout_p=0.)
    error=(explicit-reference).abs().max().item()
    assert error<5e-5,error
    scores=weights[:,:,:,35:611].mean(dim=(0,1,2)).cpu().numpy()
    assert scores.shape==(576,)
    return scores,error


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--mode',choices=['probe','explore'],required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--input',type=Path,default=Path(__file__).with_name('input_manifest.json'))
    parser.add_argument('--confirmation',action='store_true')
    args=parser.parse_args()
    assert os.environ.get('PBS_JOBID') and not args.output.exists()
    for key in ['SAVE_NUM_LIST','PRUNED_LAYER_LIST','METHOD_PRE','PRUNE_STG','METHOD_LLM','SIZE','X','Y','DATASET']:
        os.environ.pop(key,None)
    import torch
    from PIL import Image
    from llava.model.language_model.llava_llama import LlavaConfig
    from llava.model.builder import load_pretrained_model
    from llava.constants import IMAGE_TOKEN_INDEX
    from llava.conversation import conv_templates
    from llava.mm_utils import tokenizer_image_token,process_images
    torch.manual_seed(SEED)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    assert torch.cuda.device_count()==1
    models=json.loads((ROOT/'artifacts/models.json').read_text())
    path=models['liuhaotian/llava-v1.5-7b']['path']
    cfg=LlavaConfig.from_pretrained(path);cfg.pruned_config=None
    cfg.mm_vision_tower=models['openai/clip-vit-large-patch14-336']['path']
    started=time.perf_counter()
    tokenizer,model,processor,_=load_pretrained_model(path,None,'llava-v1.5-7b',
        config=cfg,device_map='cuda:0',attn_implementation='flash_attention_2')
    model.eval();torch.cuda.synchronize();load_seconds=time.perf_counter()-started
    assert model.config.image_aspect_ratio=='pad'
    assert processor.size=={'shortest_edge':336} and processor.crop_size=={'height':336,'width':336}
    source=args.input
    manifest=json.loads(source.read_text())
    if args.mode=='probe':manifest['examples']=manifest['examples'][:5]
    measurements=[]
    with torch.inference_mode():
        for e in manifest['examples']:
            started=time.perf_counter()
            image=ROOT/e['image_path'] if 'image_path' in e else ROOT/'artifacts/textvqa200/images'/(e['image_id']+'.jpg')
            assert hashlib.sha256(image.read_bytes()).hexdigest()==e['image_sha256']
            conv=conv_templates['vicuna_v1'].copy()
            conv.append_message(conv.roles[0],'<image>\n'+e['prompt']);conv.append_message(conv.roles[1],None)
            prompt=conv.get_prompt()
            ids=tokenizer_image_token(prompt,tokenizer,IMAGE_TOKEN_INDEX,return_tensors='pt').unsqueeze(0).cuda()
            assert (ids[0]==IMAGE_TOKEN_INDEX).nonzero().flatten().tolist()==[35]
            question=e['prompt'].split('\n')[0]
            prefix=prompt[:prompt.index('<image>\n')+len('<image>\n')]
            a=tokenizer_image_token(prefix,tokenizer)
            b=tokenizer_image_token(prefix+question,tokenizer)
            assert ids[0,:len(a)].tolist()==a and ids[0,:len(b)].tolist()==b
            assert ''.join(tokenizer.decode(ids[0,len(a):len(b)].tolist()).split())==''.join(question.split())
            query_positions=list(range(len(a)+575,len(b)+575))
            assert query_positions and min(query_positions)>=611
            with Image.open(image) as im:
                size=im.size
                pixels=process_images([im.convert('RGB')],processor,model.config).to('cuda',torch.float16)
            embeds=model.prepare_inputs_labels_for_multimodal(ids,None,None,None,None,pixels,image_sizes=[size])[4]
            positions=torch.arange(embeds.shape[1],device='cuda').unsqueeze(0)
            captured={}
            attn=model.model.layers[2].self_attn
            def hook(module,inputs,kwargs):
                captured['h']=kwargs['hidden_states'].clone()
                captured['pos']=kwargs['position_ids'].clone()
                raise Captured()
            handle=attn.register_forward_pre_hook(hook,with_kwargs=True)
            try:model(inputs_embeds=embeds,position_ids=positions,use_cache=False,return_dict=True)
            except Captured:pass
            finally:handle.remove()
            scores,error=attention_scores(attn,captured['h'],captured['pos'],query_positions)
            features=embeds[0,35:611].float()
            features=features/features.norm(dim=-1,keepdim=True)
            cosine=(features@features.T).cpu().numpy()
            if args.confirmation:
                sys.path.insert(0,str(ROOT/'experiments/representation_groups'))
                from selection import select_groups
                e['groups']=[g for g in select_groups(cosine,e['question_id']) if g['kind'] in ['uniform','diverse']]
                e['groups'].extend(g for g in question_groups(scores,cosine) if g['kind']=='question_top')
                assert len(e['groups'])==6
            else:e['groups'].extend(question_groups(scores,cosine))
            e['question_selection']=dict(query_positions=query_positions,decoded_question=question,
                scores=scores.tolist(),sdpa_max_abs_error=error,
                cosine_sha256=hashlib.sha256(cosine.tobytes()).hexdigest())
            measurements.append(time.perf_counter()-started)
            print(f'Selected {e["question_id"]}, {len(e["groups"])} groups, attention check {error}',flush=True)
    manifest.setdefault('semantic_selection',{}).update(selection_job=os.environ['PBS_JOBID'],load_seconds=load_seconds,
        selection_seconds=measurements,input_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        attention='Layer 2 (third decoder block), full unpruned prefix; FP16 Q/K/RoPE, FP32 masked softmax; average heads and question queries, exclude OCR/instructions as queries',
        selection_note='Diagnostic selection at layer 2 also evaluated at boundary 0; not a deployable zero-cost pre-decoder pruning policy')
    args.output.write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':main()
