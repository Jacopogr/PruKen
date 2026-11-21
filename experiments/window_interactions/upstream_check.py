"""Compare prompt-prefill logits and actual retained positions with the vendored pruning branch."""
import os
from unittest.mock import patch

from design import patches


def check_windows(model, engine, embeds, positions, layer, target, close):
    import torch
    from llava.model.language_model.modeling_llama_self import get_token_list

    checks = []
    config = model.model.config
    for window in (None, 0, 78, 143):
        selected = () if window is None else patches([window])
        settings = {'SIZE': '2'}
        if window is not None:
            r, c = divmod(window, 12)
            assert tuple(get_token_list(2, c+1, r+1)) == selected
            settings.update(X=str(c+1), Y=str(r+1))
        expected = [*range(35), *(35+i for i in selected), *range(611, embeds.shape[1])]
        seen = []
        def capture(module, args, kwargs):
            seen.append(kwargs['position_ids'][0].tolist())
        pruning = dict(K=layer, image_token_start_index=35, image_token_length=576,
                       max_num_trunction=len(selected))
        handle = model.model.layers[layer].register_forward_pre_hook(capture, with_kwargs=True)
        try:
            with patch.dict(os.environ, settings), patch.object(config, 'pruned_config', pruning):
                ordinary = model(inputs_embeds=embeds, position_ids=positions, use_cache=False).logits[:, -1:].float()
        finally:
            handle.remove()
        assert seen == [expected]
        # CUDA events bracket the prefix and remaining decoder including projection.
        start, split, end = (torch.cuda.Event(enable_timing=True) for _ in range(3))
        def mark_boundary(module, args):
            split.record()
        hook = model.model.layers[layer].register_forward_pre_hook(mark_boundary)
        try:
            start.record()
            manual = engine.forward(embeds, positions, layer, selected)
            end.record()
            end.synchronize()
        finally:
            hook.remove()
        result = close(manual, ordinary, f'upstream_window_{window}', [target])
        checks.append(dict(result, prefix_ms=start.elapsed_time(split), suffix_ms=split.elapsed_time(end)))
    return checks
