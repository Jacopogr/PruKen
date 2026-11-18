"""Direct decoder execution with per-layer caches and original RoPE positions."""
from contextlib import contextmanager


class Engine:
    def __init__(self,model):
        self.model=model

    def forward(self,embeds,positions,boundary,selected,cache=None,prefill=True,last=1):
        import torch
        h=embeds;pos=positions
        for index,layer in enumerate(self.model.model.layers):
            if prefill and index==boundary:
                keep=torch.tensor(list(range(35))+[35+i for i in selected]+list(range(611,h.shape[1])),device=h.device)
                h=h[:,keep,:];pos=positions[:,keep]
            mask=None
            if 'FlashAttention' not in type(layer.self_attn).__name__:
                past=cache.get_seq_length(index) if cache is not None else 0
                qlen=h.shape[1]
                allowed=torch.arange(past+qlen,device=h.device)[None,:]<=past+torch.arange(qlen,device=h.device)[:,None]
                mask=torch.zeros((qlen,past+qlen),device=h.device,dtype=h.dtype).masked_fill(~allowed,torch.finfo(h.dtype).min)[None,None]
            h=layer(h,attention_mask=mask,position_ids=pos,past_key_value=cache,
                    output_attentions=False,use_cache=cache is not None)[0]
            if prefill:
                expected=embeds.shape[1] if index<boundary else embeds.shape[1]-576+len(selected)
                assert h.shape[1]==expected
                if cache is not None:assert cache.get_seq_length(index)==expected
        return self.model.lm_head(self.model.model.norm(h[:,-last:,:])).float()

    @contextmanager
    def intervention(self,positions,boundary,selected):
        """Independent full-model reference, with pruning hooks and no cache."""
        import torch
        keep=torch.tensor(list(range(35))+[35+i for i in selected]+list(range(611,positions.shape[1])),device=positions.device)
        handles=[]
        def hook(index):
            def pre(module,inputs,kwargs):
                h=inputs[0][:,keep,:] if index==boundary else inputs[0]
                mask=kwargs.get('attention_mask')
                if mask is not None:mask=mask[:,:,keep,:][:,:,:,keep]
                return (h,)+inputs[1:],dict(kwargs,position_ids=positions[:,keep],attention_mask=mask)
            return pre
        try:
            for index in range(boundary,len(self.model.model.layers)):
                handles.append(self.model.model.layers[index].register_forward_pre_hook(hook(index),with_kwargs=True))
            yield
        finally:
            for handle in handles:handle.remove()
