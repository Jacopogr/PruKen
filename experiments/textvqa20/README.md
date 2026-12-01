# TextVQA-20 baseline

Upstream: `75909b2936a13d7214e83514f0bc0cb9cc91139e`. No commits/pushes made.

## Protocol

- First 20 rows of the official LLaVA `llava_textvqa_val_v051_ocr.jsonl`,
  retaining file order (a deterministic smoke-test sample, not a representative
  estimate of the benchmark). `subset.json` records source SHA256, native
  question IDs, image IDs, image hashes, and unmodified OCR prompts.
- `vicuna_v1`, image marker followed by original three-line question / reference
  OCR / single-word-or-phrase instruction. Rendered prompts saved per example.
- LLaVA-1.5-7B + CLIP ViT-L/14-336, FP16 without quantization, batch 1,
  FlashAttention 2.5.9.post1, greedy decoding, one beam, max 128 new tokens.
- Full model first; then official `allbench_divprune_random.sh` configuration
  `[0,20]` / `[284,38]` (nominal average budget 192), seeds 0,1,2.
- One complete warm-up generation per fresh process, then reset RNG. CUDA
  synchronization surrounds timings. Loading, preprocessing/H2D, and generation
  are separate. Generation includes vision encoder, pruning, prefill and decode.
- PyTorch peak allocated/reserved memory includes resident weights; loading peak
  is separate. These are allocator measurements, not total device process memory.
- Hooks verify all 32 prefill lengths; kept indices verify counts, uniqueness and
  ranges. Every input must have exactly one image marker at index 35 and 576
  original patches. Fail closed if either hard-coded upstream offset is invalid.
- Scores use upstream `TextVQAAccuracyEvaluator` and `eval_textvqa.eval_single`,
  with the official image-ID plus normalized-question annotation mapping.
- Fixed seeds and greedy decoding do not guarantee bitwise agreement across
  different hardware/library builds.

## Environment and reproduction

Follow [DATA_DOWNLOAD.md](DATA_DOWNLOAD.md) for complete download, extraction and
sample verification commands before running the experiment.

From repository root:

```bash
bash experiments/textvqa20/setup.sh
python3 experiments/textvqa20/download_models.py
# Place the official files listed below in artifacts/ (download links below).
python3 experiments/textvqa20/prepare.py
qsub experiments/textvqa20/baseline.pbs
# After completion (replace JOBID with the full PBS ID):
python3 experiments/textvqa20/summarize.py artifacts/run-JOBID --examples 5000
```

`setup.sh` installs an inference-only subset of upstream dependencies, using
Python 3.11.3 because several upstream pins (e.g. contourpy 1.3.2) exclude the
README's Python 3.10. Training, web UI and quantization dependencies are omitted.
No editable install: the runner imports the vendored source explicitly. The resolved versions are pinned in `requirements.lock.txt`. All
resolved dependencies are recorded in each run's `pip-freeze.txt`.

PBS `shortGPUQ` has a 07:59:00 maximum. The baseline requests one hour, 64 GiB RAM,
4 CPUs and an exclusive two-GPU H100 node, uses only device 0, and disables PBS
reruns. The diagnostic exposed both devices with CUDA_VISIBLE_DEVICES unset;
exclusive allocation avoids guessing a device belonging to another job. This
reserves two GPUs even though inference uses one. Change allocation only after
verifying the site's device-assignment mechanism. Host g06-n01 succeeded; the
first diagnostic on g05-n01 failed before producing output (PBS exit -10).

Outputs: `artifacts/run-<PBS_JOBID>/`, with answers, per-example score/timing,
rendered prompts, kept indices, layer lengths, summaries, versions and job log.
Output folders cannot overwrite previous runs. `artifacts/` and `.venv/` are
ignored by Git. A lightweight export of the first run is available in the
[versioned evidence bundle](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/textvqa20/results/2026-11-13/README.md), including all 80 answers.
Keep the original artifacts with the presentation evidence.

## Data sources and licenses

- [Official LLaVA evaluation instructions](https://github.com/haotian-liu/LLaVA/blob/main/docs/Evaluation.md):
  [eval.zip](https://drive.google.com/file/d/1atZSBBrAX54yYpxtVVW33zFvcnaHeFPy/view).
  Extract only `textvqa/llava_textvqa_val_v051_ocr.jsonl` as `artifacts/questions.jsonl`.
- [TextVQA annotations](https://dl.fbaipublicfiles.com/textvqa/data/TextVQA_0.5.1_val.json)
  as `artifacts/TextVQA_0.5.1_val.json`;
  [images](https://dl.fbaipublicfiles.com/textvqa/images/train_val_images.zip)
  as `artifacts/train_val_images.zip` (6.6 GiB). `prepare.py` extracts only selected images.
  [TextVQA](https://textvqa.org/dataset/) specifies CC BY 4.0; attribution to the
  TextVQA authors (Singh et al., “Towards VQA Models That Can Read”, 2019) is retained here. Images are not committed.
- [LLaVA model card](https://huggingface.co/liuhaotian/llava-v1.5-7b): Llama 2
  Community License; intended for research. Revision pinned in download script.
- [CLIP model card](https://huggingface.co/openai/clip-vit-large-patch14-336): MIT.
  Resolved revision and local paths recorded in `artifacts/models.json`.
- [FlashAttention v2.5.9](https://github.com/Dao-AILab/flash-attention/tree/v2.5.9):
  Ampere/Ada/Hopper supported. H100 is Hopper; P100/V100 are not suitable for FA2.

## Upstream change

`modeling_llama_self.py`: initialize `K=None` before the optional pruning config.
Previously the full-model path referenced an unbound local `K`. All pruning
algorithms, scoring, licenses and attributions are retained. The offset 35 is
verified at runtime rather than silently assumed or changed.
