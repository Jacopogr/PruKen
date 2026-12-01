#!/bin/bash
set -eo pipefail
cd "$PBS_O_WORKDIR"
source /etc/profile.d/modules.sh
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTHONHASHSEED=0
run="artifacts/measurement-robustness-${PBS_JOBID}"
mkdir "$run"
exec > "$run/job.log" 2>&1
mkdir "$run/source"
cp experiments/measurement_confirmation/{robustness*,variants.py,ROBUSTNESS_PROTOCOL.txt} "$run/source/"
cp experiments/measurement_validity/{run.py,verify.py,engine.py,protocol.py} "$run/source/"
cp experiments/measurement_confirmation/robustness_manifest.json "$run/manifest.json"
sha256sum "$run/source/"* "$run/manifest.json" > "$run/SOURCE_SHA256SUMS"
git rev-parse HEAD > "$run/git-head.txt"
git diff > "$run/source.patch"
.venv/bin/python experiments/textvqa200/gpu_guard.py --output "$run/gpu-assignment.json" --env-file "$run/gpu.env"
source "$run/gpu.env"
nvidia-smi
.venv/bin/python -m pip freeze > "$run/environment.txt"
for profile in fp16-flash fp16-eager fp32-eager; do
  backend=eager
  precision=fp16
  if [ "$profile" = fp16-flash ]; then backend=flash_attention_2; fi
  if [ "$profile" = fp32-eager ]; then precision=fp32; fi
  .venv/bin/python experiments/measurement_validity/run.py --manifest "$run/manifest.json" --mode calibration --dtype "$precision" --backend "$backend" --output "$run/$profile"
  .venv/bin/python experiments/measurement_validity/verify.py --manifest "$run/manifest.json" "$run/$profile"
done
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python experiments/measurement_confirmation/robustness_analysis.py "$run"
