# Window-Group Interaction Pilot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Measure whether groups of 2, 4 and 8 paper windows (2×2 patches) kept at an early decoder layer contribute more or less than the sum of their single windows, for five group-selection criteria, on the 204 score-1 TextVQA-400 examples.

**Architecture:** A pure-Python protocol module (geometry, group construction, readouts, interaction statistics) is shared by a GPU runner and a CPU analysis. The runner computes the decoder prefix once per example and layer, then evaluates all kept-window sets in batches through the remaining layers with teacher forcing. A probe job validates the batched path against the existing `measurement_validity/engine.py` and against the upstream paper code before the main run.

**Tech Stack:** Python 3.11, PyTorch 2.1.2, Transformers 4.37.2, FlashAttention 2.5.9, vendored LLaVA-1.5-7B (`third_party/information-horizon`), numpy, pytest, PBS on the UniTN HPC cluster.

**Spec:** the design agreed in the conversation of 2026-11-17/19, summarised here (no separate spec file):

| Item | Decision |
|---|---|
| Examples | 204 score-1 examples from `experiments/textvqa400/results/2026-11-18/score1_examples.json`; reference = `reference_ids` (generated ids) |
| Prompt | Original OCR prompt, `vicuna_v1` (as the paper and the 400 baseline) |
| Unit | Paper window 2×2: window `w = 12r + c` = patches `48r + 2c + {0, 1, 24, 25}` = upstream `get_token_list(2, x=c+1, y=r+1)` |
| Intervention | Before decoder layer K keep only the visual tokens of a window set; original RoPE positions; all text kept (same as upstream and `Engine`) |
| Layers K | 0, 1, 2, 4, 8 |
| Primary comparison | Group vs no visual token (the paper's void) |
| Secondary comparison | Group + context vs context; context = top 4 eligible windows by single gain |
| Starts | Three starts per comparison: rank 0 (high), round(0.5·(n−1)) (median), round(0.9·(n−1)) (low) among eligible candidates ranked by single gain |
| Criteria | spatial, similar, diverse, pertinence, random (5 draws); groups nested (prefixes of one order), all start from the same start window |
| Sizes | 2, 4, 8 windows (8, 16, 32 patches); size 1 = single window |
| Readouts | p_first (paper), lp_first, lp_content, lp_seq, lp_seq_eos, tf_match; no free generation |

## Global Constraints

- Model, prompt, precision: LLaVA-1.5-7B, FP16, `flash_attention_2` on H100 (`eager` allowed for V100), batch rows only differ in kept visual tokens.
- Before importing LLaVA, unset `SAVE_NUM_LIST, PRUNED_LAYER_LIST, METHOD_PRE, PRUNE_STG, METHOD_LLM, SIZE, X, Y, DATASET` (the vendored attention changes RoPE length when `SAVE_NUM_LIST` is set).
- Visual tokens occupy sequence positions 35..610 (asserted, as in every earlier runner).
- Eligible window: padding fraction ≤ 0.5 under LLaVA `image_aspect_ratio='pad'` (centred square padding). All 144 singles are measured; only eligible windows are ranked or used in groups.
- Seed `2026111901`; random draws seeded by `f'{seed}:{question_id}:{layer}:{comparison}:{start_label}:{draw}'`.
- Bare SentencePiece piece id `29871`; EOS id `2`.
- Outputs under `artifacts/window-groups-<PBS_JOBID>/` (Git-ignored); never overwrite an existing run directory.
- `shortGPUQ` walltime ≤ 07:59:00; `place=shared` with `experiments/textvqa200/gpu_guard.py` (as `contextual_removal/run.pbs`).
- No changes to vendored upstream files.

## Review Focus

1. Reference starting with the bare piece `29871` (37/204 examples): `lp_content` must read the first non-`29871` position, not position 0; test in Task 1.
2. Very elongated images: fewer eligible windows; start ranks and the 8-window groups must still be valid (≥ 12 eligible after removing context) or the example/comparison is skipped and logged, never crashes; test in Task 1.
3. Duplicate window sets across criteria (e.g. spatial and similar coincide): evaluated once, referenced by every group; test in Task 1.
4. Resuming an interrupted shard: already completed (example, layer) records are skipped, a truncated last line is ignored; test in Task 3.
5. Batched FlashAttention numerics: batched suffix must match single-sequence `Engine.forward` within logit 0.0625; checked in the probe (Task 4), not assumed.

---

### Task 1: Protocol module (pure Python)

**Files:**
- Create: `experiments/window_groups/protocol.py`
- Test: `experiments/window_groups/test_protocol.py`

**Interfaces:**
- Produces:
  - constants `GRID=24, WGRID=12, NWIN=144, OFFSET=35, PATCHES=576, SPACE_PIECE=29871, EOS=2, LAYERS=[0,1,2,4,8], SIZES=[2,4,8], CONTEXT_SIZE=4, RANDOM_DRAWS=5, SEED=2026111901, CRITERIA=['spatial','similar','diverse','pertinence']`
  - `window_tokens(w:int)->list[int]`, `upstream_xy(w:int)->tuple[int,int]`, `tokens_of(windows)->list[int]` (sorted patch indices)
  - `padding_fraction(w:int, width:int, height:int)->float`, `eligible_windows(width,height,max_padding=0.5)->list[int]`
  - `rank_windows(gains:dict[int,float], candidates)->list[int]` (desc gain, ties by index)
  - `start_positions(n:int)->dict[str,int]` → `{'high':0,'median':round(.5*(n-1)),'low':round(.9*(n-1))}`
  - `companion_order(criterion, start, candidates, *, cosine=None, attention=None, rng=None)->list[int]` (start excluded)
  - `build_groups(question_id, layer, comparison, ranked, cosine, attention, excluded=())->list[dict]` with keys `comparison,start_label,start_rank,start_window,criterion,draw,size,windows`
  - `context_windows(ranked)->list[int]` (first `CONTEXT_SIZE`)
  - `readouts(token_logprobs:list[float], reference_ids:list[int], first_argmax_ok:list[bool])->dict` with `p_first,lp_first,lp_content,lp_seq,lp_seq_eos,tf_match` (logprobs have length T+1, last = EOS)
  - `interaction(value, base:frozenset, windows)->dict` with `joint_gain,sum_singles,best_single,excess` where `value(frozenset)->float`

- [ ] **Step 1: Write the failing tests** in `test_protocol.py`:
  - `test_window_matches_upstream`: for all w, `window_tokens(w) == get_token_list(2,*upstream_xy(w))` re-implemented in the test from `modeling_llama_self.py:102-112`; `window_tokens(0)==[0,1,24,25]`, `window_tokens(143)==[550,551,574,575]`; union of all windows is `range(576)`.
  - `test_padding`: square image → all fractions 0; `width=200,height=100` → row 0 and row 11 fully padding (1.0), rows 3..8 zero; `eligible_windows(200,100)` has 72 windows.
  - `test_start_positions`: `start_positions(144)=={'high':0,'median':72,'low':129}`; `start_positions(140)=={'high':0,'median':70,'low':125}`.
  - `test_orders`: spatial order from w=0 begins `[1,12,13]` (distance then index); similar order follows decreasing cosine; diverse is greedy max-min (hand-built 4×4 cosine); pertinence descending attention; random reproducible for the same seed string and different for another draw.
  - `test_groups_nested_and_deduplicated`: per (start, criterion, draw) sizes 2,4,8 are prefixes; every group contains its start; no group contains an excluded window; total groups per comparison = 3 starts × (4 + 5) × 3 sizes = 81.
  - `test_small_pool_skipped`: with 10 candidates `build_groups` returns `[]`.
  - `test_readouts_space_piece`: `reference_ids=[29871, 500]`, logprobs `[-0.1,-2.0,-0.5]` → `lp_first=-0.1`, `lp_content=-2.0`, `lp_seq=-2.1`, `lp_seq_eos=-2.6`, `p_first=exp(-0.1)`; `tf_match` true only if all flags true.
  - `test_interaction`: additive toy `value` → excess 0; superadditive toy → positive excess; base respected (singles are base ∪ {w}).

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd experiments/window_groups && python3 -m pytest -q test_protocol.py`
Expected: FAIL (`ModuleNotFoundError: protocol`)

- [ ] **Step 3: Implement `protocol.py`** (numpy only). Padding: content occupies `[(side-width)//2, (side-width)//2+width)` of `side=max(width,height)` horizontally (same vertically), normalised by `side`; window c spans `[c/12,(c+1)/12)`; padding fraction = 1 − overlap area / window area. Spatial distance = Euclidean on the 12×12 grid. Similar = decreasing `cosine[start, w]`. Diverse = repeatedly add the candidate minimising its max cosine to the chosen set. `build_groups` needs ≥ 1 + max(SIZES) + 3 candidates (else `[]`).

- [ ] **Step 4: Run tests to verify they pass** — same command, Expected: all PASS.

- [ ] **Step 5: Commit** `git add experiments/window_groups/protocol.py experiments/window_groups/test_protocol.py && git commit -m "window_groups: protocol for windows, groups and readouts"`

### Task 2: Manifest preparation (CPU)

**Files:**
- Create: `experiments/window_groups/prepare.py` (writes `experiments/window_groups/manifest.json`, replacing the untracked draft)
- Test: `experiments/window_groups/test_prepare.py`

**Interfaces:**
- Consumes: `experiments/textvqa400/results/2026-11-18/score1_examples.json`, `experiments/textvqa400/subset.json` (image sha256), `protocol` constants.
- Produces: `manifest.json` with top-level `source, source_sha256, subset_sha256, images_dir='artifacts/textvqa400/images', seed, layers, sizes, context_size, random_draws, criteria, start_labels, max_padding=0.5, count=204, examples[]`; each example `question_id, image_id, image_sha256, prompt, rendered_prompt, answer, reference_ids, starts_with_space_piece`. Function `build_manifest(root:Path)->dict`.

- [ ] **Step 1: Write failing test** `test_manifest`: `build_manifest(ROOT)` has `count==204`, unique question ids, every `reference_ids` non-empty, `sum(starts_with_space_piece)==37`, every example has a 64-hex `image_sha256`, and `layers==[0,1,2,4,8]`.
- [ ] **Step 2: Run** `python3 -m pytest -q test_prepare.py` → FAIL.
- [ ] **Step 3: Implement** `build_manifest` and a `main()` that writes the file and refuses to replace a different existing manifest unless `--force`.
- [ ] **Step 4: Run** test → PASS; run `python3 prepare.py --force` once, file written.
- [ ] **Step 5: Commit** manifest, script, test.

### Task 3: GPU runner

**Files:**
- Create: `experiments/window_groups/model.py` (model loading, example tensors, prefix, batched suffix, attention, window features)
- Create: `experiments/window_groups/run.py` (orchestration, sharding, resume, output)
- Test: `experiments/window_groups/test_run.py` (CPU: resume logic and condition planning only)

**Interfaces:**
- Consumes: Task 1 protocol, Task 2 manifest, `experiments/measurement_validity/engine.py` (only in the probe).
- Produces (`model.py`):
  - `load(backend:str)->(tokenizer, model, processor)` (FP16, cuda:0, `pruned_config=None`)
  - `prepare_example(tokenizer, model, processor, example, root)->Example` dataclass with `embeds (1,n,4096)`, `teacher (1,n+T,4096)` (= prompt + all T reference embeddings), `positions (1,n+T)`, `targets (T+1,)` (= reference + EOS), `n`, `width`, `height`
  - `prefix(model, ex, boundary)->Tensor` hidden state entering layer `boundary` for the full teacher sequence
  - `evaluate(model, ex, h, boundary, window_sets:list[tuple[int,...]], token_budget:int)->list[dict]` returning per set `{'logprobs':[T+1 floats], 'argmax_ok':[T+1 bools]}`; rows batched by equal length, batch size `max(1, token_budget // length)`
  - `window_features(h, ex)->np.ndarray (144,4096)` mean of the 4 visual rows of each window at the boundary, and `cosine(features)->(144,144)`
  - `pertinence(model, h, ex, boundary)->np.ndarray (144,)` attention of the last prompt token (position n−1) to each window's 4 tokens in layer `boundary`, summed over tokens, averaged over heads (explicit Q·K with RoPE, FP32 softmax, as `semantic_groups/build_manifest.py:19-45`)
- Produces (`run.py`): CLI `--manifest --output --shard --shards --limit --token-budget --backend`; one JSONL line per (example, layer) in `<output>/records.jsonl`:
  `question_id, layer, eligible, gains_p_first (144), ranked, context, full, void, conditions:[{windows, logprobs, argmax_ok}], groups:[...build_groups output for both comparisons...], seconds`, plus `config.json` and `complete.json`.
  Plan per (example, layer): phase A sets = void, full (all 144), 144 singles; phase B ranks eligible windows by `p_first` gain, builds primary groups, context, context-comparison groups (excluded = context); phase C evaluates all new distinct sets: context, context ∪ {w} for every eligible non-context w, every group set, every context ∪ group set.

- [ ] **Step 1: Write failing tests** in `test_run.py`: `completed_keys(path)` returns `{(qid,layer)}` from a records file whose last line is truncated (ignored); `plan_sets(groups, context)` returns distinct sorted tuples and includes `context ∪ g` for every context-comparison group.
- [ ] **Step 2: Run** `python3 -m pytest -q test_run.py` → FAIL.
- [ ] **Step 3: Implement** `model.py` and `run.py` (pure helpers `completed_keys`, `plan_sets` in `run.py`, torch imported lazily so tests run without torch). Suffix: gather `keep = [0..34] + [35+t for t in tokens_of(windows)] + [611..n+T-1]` from `h` and `positions`, run `model.model.layers[boundary:]` (mask `None` for FlashAttention, causal additive mask for eager as in `Engine.forward`), then `norm`, `lm_head` on the last T+1 positions, `log_softmax` in FP32, gather `targets`.
- [ ] **Step 4: Run** tests → PASS; `python3 -m py_compile model.py run.py`.
- [ ] **Step 5: Commit.**

### Task 4: Probe (validation + budget) and PBS jobs

**Files:**
- Create: `experiments/window_groups/probe.py`, `experiments/window_groups/probe.pbs`, `experiments/window_groups/run.pbs`, `experiments/window_groups/launch.sh`

**Interfaces:**
- Consumes: Task 3 `model.py`, `run.py` functions; `Engine` from `experiments/measurement_validity/engine.py`.
- Produces: `<run>/probe/checks.json` (every check with max errors and pass flag), `<run>/probe/budget.json` (`seconds_per_example_layer`, `projected_hours`, `recommended_shards`, `walltime`), `<run>/probe/margins.json` (context-alone and void/full p_first per example/layer); exit code 1 if any check fails.

- [ ] **Step 1: Implement `probe.py`** with these checks on the first 3 manifest examples (`--examples 3`) and all five layers:
  1. `batched_vs_engine`: for sets of 0, 1, 2, 4, 8 windows and context+4, `evaluate` vs `Engine.forward(teacher, positions, boundary, tokens_of(set), last=T+1)`; max |logit-derived logprob| difference ≤ 0.0625·(T+1) on targets and identical target argmax flags, per set.
  2. `engine_vs_hooks`: for 2 sets, `Engine.forward` vs full-model forward under `Engine.intervention` (logits ≤ 0.0625).
  3. `prefix_reuse`: `evaluate` with cached `prefix` vs `evaluate` with `boundary` prefix recomputed from scratch, identical.
  4. `upstream_paper`: set `model.model.config.pruned_config={'K':boundary,'image_token_start_index':35,'image_token_length':576,'max_num_trunction':576}`, `os.environ['SIZE']='2'` (and `X,Y` from `upstream_xy(w)` for 4 windows; no `X`/`Y` for the void), call `model(input_ids=ids, images=pixels, image_sizes=[size])`, softmax of the last logit at `reference_ids[0]`; |p − our p_first| ≤ 0.005. Restore config and environment afterwards.
  5. Full pipeline for the 3 examples (writes records like `run.py`), timing → `budget.json` (204 × 5 example-layers, 4 shards default, walltime = 1.5 × projected per shard, capped at 07:59:00).
- [ ] **Step 2: `probe.pbs`** (`walltime=00:45:00`, `place=shared`, gpu_guard, offline env as `contextual_removal/run.pbs`): copy sources to `$run/source`, `pip freeze`, run `probe.py --output $run/probe`, then `run.py --limit 2 --output $run/smoke` and `analyze.py $run/smoke` (end-to-end smoke).
- [ ] **Step 3: `run.pbs`** takes `RUN_DIR, SHARD, SHARDS, WALLTIME` via `qsub -v`; runs `run.py --shard $SHARD --shards $SHARDS --output $RUN_DIR/shard-$SHARD` (resumes if present). `launch.sh <probe_run_dir>` reads `budget.json`, creates `artifacts/window-groups-main-<date>/`, submits one job per shard with the recommended walltime.
- [ ] **Step 4: Verify** `bash -n` on the three shell files and `python3 -m py_compile probe.py`.
- [ ] **Step 5: Commit.**

### Task 5: Analysis (CPU)

**Files:**
- Create: `experiments/window_groups/analyze.py`
- Test: `experiments/window_groups/test_analyze.py`

**Interfaces:**
- Consumes: one or more directories containing `records.jsonl`; `protocol.readouts`, `protocol.interaction`.
- Produces: `<out>/group_metrics.csv` (one row per example × layer × group × readout: `joint_gain, sum_singles, best_single, excess`), `<out>/summary.json` and `<out>/summary.csv` (mean excess and mean excess minus same-example random mean, with 95% bootstrap CI over examples, 2000 resamples, seed 2026111901, per layer × comparison × start × criterion × size × readout), `<out>/completeness.json` (expected vs present example-layers, skipped comparisons); optional `<out>/excess_by_size.png` if matplotlib is importable.

- [ ] **Step 1: Write failing test** `test_analysis_on_synthetic_records`: two synthetic records built with an additive value function (all excess 0) and one superadditive "diverse" group; `analyze` yields excess 0 for additive groups, the positive excess for the diverse group, random-adjusted excess equal to excess minus the mean of the random draws, and completeness flags the missing layer.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** `analyze(dirs:list[Path], out:Path, expected_layers=LAYERS)->dict` and CLI.
- [ ] **Step 4: Run** all tests: `python3 -m pytest -q experiments/window_groups` → PASS.
- [ ] **Step 5: Commit**, plus `experiments/window_groups/README.md` (protocol table above, how to run probe → launch → analyze, outputs).
