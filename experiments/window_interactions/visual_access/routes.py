"""Factorial intervention on prompt and answer queries to the visual keys in block 0."""
from contextlib import contextmanager


@contextmanager
def restrict_access(engine, prompt_length, block_prompt, block_answer):
    import torch
    if not (block_prompt or block_answer):
        yield
        return
    attn=engine.model.model.layers[0].self_attn
    assert type(attn).__name__ in ('LlamaSdpaAttention','LlamaAttention') and prompt_length>611

    def before(module,args,kw):
        pos=kw['position_ids'][0]
        mask=kw['attention_mask']
        if pos.numel()==1:
            assert int(pos[0])>=prompt_length
            if not block_answer:
                return
            # The first-layer cache still contains all original image keys.
            assert mask is not None and mask.shape==(1,1,1,int(pos[0])+1)
            rows=slice(None)
        else:
            n=pos.numel()
            assert n>=prompt_length and torch.equal(pos,torch.arange(n,device=pos.device))
            lo=611 if block_prompt else prompt_length
            hi=n if block_answer else prompt_length
            if lo==hi:
                return
            rows=slice(lo,hi)
            if mask is None:
                x=kw['hidden_states']
                future=torch.ones((n,n),device=x.device,dtype=torch.bool).triu(1)
                mask=torch.zeros_like(future,dtype=x.dtype).masked_fill(future,torch.finfo(x.dtype).min)[None,None]
            assert mask.shape==(1,1,n,n)
        masked=mask.clone()
        masked[:,:,rows,35:611]=torch.finfo(mask.dtype).min
        return args,dict(kw,attention_mask=masked)
    handle=attn.register_forward_pre_hook(before,with_kwargs=True)
    try:
        yield
    finally:
        handle.remove()


def check_routes(engine, embeds, continuation, block_prompt, block_answer):
    """Verify softmax edges, implementation, causal cached step and the first predicted token."""
    import torch
    from transformers.cache_utils import DynamicCache
    n=embeds.shape[1]
    x=torch.cat((embeds,continuation),dim=1)
    pos=torch.arange(n+1,device=x.device)[None]
    future=torch.ones((n+1,n+1),dtype=torch.bool,device=x.device).triu(1)
    mask=torch.zeros_like(future,dtype=x.dtype).masked_fill(future,torch.finfo(x.dtype).min)[None,None]
    layer=engine.model.model.layers[0]
    def run(with_weights):
        return layer(x,position_ids=pos,attention_mask=mask,use_cache=False,output_attentions=with_weights)
    ordinary=run(True)[1]
    with restrict_access(engine,n,block_prompt,block_answer):
        explicit,weights=run(True)[:2]
        actual=run(False)[0]
        torch.testing.assert_close(actual,explicit,atol=.004 if x.dtype==torch.float16 else 1e-5,rtol=.005)
        keep=torch.ones(n+1,device=x.device,dtype=torch.bool)
        keep[35:611]=False
        assert torch.equal(ordinary[:,:,:611],weights[:,:,:611])
        for rows,blocked in ((slice(611,n),block_prompt),(slice(n,n+1),block_answer)):
            old=ordinary[:,:,rows]
            new=weights[:,:,rows]
            assert old[:,:,:,35:611].float().sum().item()>0
            if blocked:
                assert new[:,:,:,35:611].count_nonzero().item()==0
                remaining=old[...,keep].float()
                error=(new[...,keep].float()-remaining/remaining.sum(-1,keepdim=True)).abs().max().item()
                assert error<(.002 if x.dtype==torch.float16 else 2e-5),error
            else:
                assert torch.equal(old,new)
        cache=DynamicCache()
        first=engine.forward(embeds,pos[:,:n],1,[],cache=cache)
        second=engine.forward(continuation,pos[:,n:],1,[],cache=cache,prefill=False)
        with engine.intervention(pos,1,[]):
            direct=engine.model(inputs_embeds=x,position_ids=pos,use_cache=False,return_dict=True).logits[:,-2:,:].float()
        error=(torch.cat((first,second),dim=1)-direct).abs().max().item()
        assert error<=(.0625 if x.dtype==torch.float16 else .001),error
    return first,error
