#!/bin/bash
set -eo pipefail
mode="$1"
cd "$PBS_O_WORKDIR"
source /etc/profile.d/modules.sh
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTHONHASHSEED=0
run="artifacts/measurement-confirmation-${mode}-${PBS_JOBID}"
mkdir "$run"
exec > "$run/job.log" 2>&1
mkdir "$run/source"
cp -r experiments/measurement_confirmation experiments/measurement_validity experiments/semantic_groups experiments/representation_groups "$run/source/"
git rev-parse HEAD > "$run/git-head.txt"
git diff > "$run/source.patch"
.venv/bin/python -c 'import sys,json; sys.path.insert(0,"experiments/measurement_confirmation"); from check_probe import sources; print(json.dumps(sources(),indent=2))' > "$run/source-hashes.json"
sha256sum third_party/information-horizon/llava/model/language_model/modeling_llama_self.py > "$run/upstream.sha256"
if [ "$mode" != probe ]; then
  : "${CONFIRMATION_PROBE_RUN:?Need successful variant probe}"
  .venv/bin/python experiments/measurement_confirmation/check_probe.py "$CONFIRMATION_PROBE_RUN" --count "$mode" --output "$run/readiness.json"
fi
.venv/bin/python experiments/textvqa200/gpu_guard.py --output "$run/gpu-assignment.json" --env-file "$run/gpu.env"
source "$run/gpu.env"
nvidia-smi
.venv/bin/python -m pip freeze > "$run/environment.txt"
if [ "$mode" = probe ]; then
  cp experiments/measurement_confirmation/probe_manifest.json "$run/manifest.json"
  for precision in fp16 fp32; do
    .venv/bin/python experiments/measurement_validity/run.py --manifest "$run/manifest.json" --mode precision --backend eager --dtype "$precision" --output "$run/precision-${precision}"
    .venv/bin/python experiments/measurement_validity/verify.py --manifest "$run/manifest.json" "$run/precision-${precision}"
  done
  .venv/bin/python experiments/measurement_validity/run.py --manifest "$run/manifest.json" --mode probe --output "$run/results"
else
  .venv/bin/python experiments/semantic_groups/build_manifest.py --confirmation --mode explore --input "experiments/measurement_confirmation/input${mode}.json" --output "$run/manifest.json"
  .venv/bin/python experiments/measurement_validity/run.py --manifest "$run/manifest.json" --mode calibration --output "$run/results"
fi
.venv/bin/python experiments/measurement_validity/verify.py --manifest "$run/manifest.json" "$run/results"
if [ "$mode" != probe ]; then
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python experiments/measurement_confirmation/analyze.py "$run"
fi
