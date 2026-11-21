"""Block only specified keys for post-image *prompt* queries in the first attention layer."""
from contextlib import contextmanager


@contextmanager
def block_read(engine, keys, prompt_length):
    import torch
    if not keys:
        yield
        return
    assert prompt_length>611 and len(set(keys))==len(keys) and min(keys)>=0 and max(keys)<576
    attention=engine.model.model.layers[0].self_attn
    assert type(attention).__name__ in ('LlamaAttention','LlamaSdpaAttention')
    def pre(module,args,kwargs):
        pos=kwargs['position_ids']
        if pos.shape[1]==1:
            assert pos[0,0].item()>=prompt_length
            return
        mask=kwargs['attention_mask']
        assert pos.shape[1]>=prompt_length and torch.equal(pos[0],torch.arange(pos.shape[1],device=pos.device))
        if mask is None:
            # In ordinary full-model calls SDPA can construct causality inside the kernel.
            x=kwargs['hidden_states']
            future=torch.ones((pos.shape[1],pos.shape[1]),dtype=torch.bool,device=x.device).triu(1)
            mask=torch.zeros_like(future,dtype=x.dtype).masked_fill(future,torch.finfo(x.dtype).min)[None,None]
        assert mask.shape==(1,1,pos.shape[1],pos.shape[1])
        mask=mask.clone()
        mask[:,:,611:prompt_length,[35+k for k in keys]]=torch.finfo(mask.dtype).min
        return args,dict(kwargs,attention_mask=mask)
    handle=attention.register_forward_pre_hook(pre,with_kwargs=True)
    try:
        yield
    finally:
        handle.remove()


def probe(engine, embeds, continuation, keys):
    """Check actual softmax weights, collateral rows, masked cached vs independent logits."""
    import torch
    from transformers.cache_utils import DynamicCache
    n=embeds.shape[1]
    x=torch.cat([embeds,continuation],dim=1)
    pos=torch.arange(x.shape[1],device=x.device)[None]
    layer=engine.model.model.layers[0]
    causal=torch.ones((x.shape[1],x.shape[1]),device=x.device,dtype=torch.bool).triu(1)
    mask=torch.zeros_like(causal,dtype=x.dtype).masked_fill(causal,torch.finfo(x.dtype).min)[None,None]
    def weights():
        return layer(x,attention_mask=mask,position_ids=pos,output_attentions=True,use_cache=False)[1]
    ordinary=weights()
    columns=[35+k for k in keys]
    before=ordinary[:,:,611:n,columns].sum(-1).mean().item()
    with block_read(engine,keys,n):
        explicit,masked=layer(x,attention_mask=mask,position_ids=pos,output_attentions=True,use_cache=False)[:2]
        actual=layer(x,attention_mask=mask,position_ids=pos,output_attentions=False,use_cache=False)[0]
        kernel_error=(explicit-actual).abs().max().item()
        torch.testing.assert_close(actual,explicit,atol=.004 if x.dtype==torch.float16 else 1e-5,rtol=.005)
        del actual,explicit
        assert before>0 and masked[:,:,611:n,columns].count_nonzero().item()==0
        assert torch.equal(masked[:,:,:611],ordinary[:,:,:611]) and torch.equal(masked[:,:,n:],ordinary[:,:,n:])
        # For an affected row the other probabilities must equal the old ones renormalized.
        keep=torch.ones(x.shape[1],device=x.device,dtype=torch.bool)
        keep[columns]=False
        old=ordinary[:,:,611:n,:].float()[...,keep]
        new=masked[:,:,611:n,:].float()[...,keep]
        error=(new-old/old.sum(-1,keepdim=True)).abs().max().item()
        assert error < (.002 if x.dtype==torch.float16 else 2e-5),error
        del ordinary,masked,old,new
        selected=list(keys)
        cache=DynamicCache()
        prompt=engine.forward(embeds,pos[:,:n],1,selected,cache=cache)
        step=engine.forward(continuation,pos[:,n:],1,selected,cache=cache,prefill=False)
        with engine.intervention(pos,1,selected):
            direct=engine.model(inputs_embeds=x,position_ids=pos,use_cache=False,return_dict=True).logits[:,-2:,:].float()
        error_logits=(torch.cat([prompt,step],dim=1)-direct).abs().max().item()
        assert error_logits <= (.0625 if x.dtype==torch.float16 else .001),error_logits
    return dict(kernel_max_error=kernel_error,normal_attention_mass=before,masked_attention_mass=0.,unblocked_probability_error=error,
                cache_reference_max_logit_error=error_logits)
