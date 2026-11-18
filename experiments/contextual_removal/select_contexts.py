"""Run the vendored DivPrune selector and freeze visual contexts before scoring."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

from design import LAYERS, SOURCE_SHA256, candidate_design

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "third_party/information-horizon"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--backend", choices=["flash_attention_2", "eager"], default="flash_attention_2")
    args = parser.parse_args()
    assert os.environ.get("PBS_JOBID"), "Run GPU selection inside PBS"
    for key in ["SAVE_NUM_LIST", "PRUNED_LAYER_LIST", "METHOD_PRE", "PRUNE_STG", "METHOD_LLM", "SIZE", "X", "Y", "DATASET"]:
        os.environ.pop(key, None)

    import torch
    from PIL import Image
    from llava.mm_utils import process_images
    from llava.model.builder import load_pretrained_model
    from llava.model.language_model.llava_llama import LlavaConfig

    assert torch.cuda.device_count() == 1
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.benchmark = False
    source = ROOT / "experiments/joint_coding/manifest.json"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA256
    manifest = json.loads(source.read_text())
    assert len(manifest["examples"]) == len({e["image_id"] for e in manifest["examples"]}) == 20
    model_paths = json.loads((ROOT / "artifacts/models.json").read_text())
    model_path = model_paths["liuhaotian/llava-v1.5-7b"]["path"]
    config = LlavaConfig.from_pretrained(model_path)
    config.pruned_config = None
    config.mm_vision_tower = model_paths["openai/clip-vit-large-patch14-336"]["path"]
    started = time.perf_counter()
    _, model, processor, _ = load_pretrained_model(
        model_path, None, "llava-v1.5-7b", config=config,
        device_map="cuda:0", attn_implementation=args.backend,
    )
    model.eval()
    torch.cuda.synchronize()
    load_seconds = time.perf_counter() - started
    with torch.inference_mode():
        for example in manifest["examples"]:
            started = time.perf_counter()
            image_path = ROOT / example["image_path"]
            assert hashlib.sha256(image_path.read_bytes()).hexdigest() == example["image_sha256"]
            with Image.open(image_path) as image:
                pixels = process_images([image.convert("RGB")], processor, model.config).to("cuda", torch.float16)
            features = model.encode_images(pixels)[0]
            assert len(features) == 576
            selected, distances = model.DivPrune(features, 576, num_save=144)
            order = selected.tolist()
            # Verify the smaller context against a separate upstream call.
            small, _ = model.DivPrune(features, 576, cosine_matrix=distances, num_save=72)
            assert order[:72] == small.tolist()
            groups, retained = candidate_design(example["question_id"], order)
            example["divprune_order"] = order
            example["deletion_groups"] = groups
            example["retained_sets"] = retained
            torch.cuda.synchronize()
            example["selection_seconds"] = time.perf_counter() - started
            print(f"Selected contexts for {example['question_id']}: {len(retained)} retained sets", flush=True)

    manifest.update(
        layers=list(LAYERS), variant_all_coalitions=True, complete_candidates_only=False,
        variant_scope="All contextual deletions and shared standalone controls",
        contextual_removal={"source_sha256": SOURCE_SHA256, "selector_load_seconds": load_seconds,
                           "backend": args.backend, "gpu": torch.cuda.get_device_name(0)},
    )
    manifest.pop("joint_pilot", None)
    args.output.write_text(json.dumps(manifest, indent=2) + "\n")
    manifest["examples"] = manifest["examples"][:2]
    manifest["validate_variant_subsets"] = True
    manifest["strict_variant_probability"] = False
    args.output.with_name("probe_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
