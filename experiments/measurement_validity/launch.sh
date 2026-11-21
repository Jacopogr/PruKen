#!/bin/bash
set -eo pipefail
mode="$1"
cd "$PBS_O_WORKDIR"
source /etc/profile.d/modules.sh
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTHONHASHSEED=0
run="artifacts/measurement-validity-${mode}-${PBS_JOBID}"
mkdir "$run"
exec > "$run/job.log" 2>&1
mkdir "$run/source"
cp -r experiments/measurement_validity "$run/source/"
cp experiments/textvqa200/gpu_guard.py "$run/source/"
cp experiments/measurement_validity/manifest.json "$run/manifest.json"
git rev-parse HEAD > "$run/git-head.txt"
git diff > "$run/source.patch"
sha256sum third_party/information-horizon/llava/model/language_model/modeling_llama_self.py > "$run/upstream.sha256"
if [ "$mode" = calibration ]; then
  : "${MEASUREMENT_PROBE_RUN:?Set MEASUREMENT_PROBE_RUN to a successful probe directory}"
  .venv/bin/python experiments/measurement_validity/check_probe.py "$MEASUREMENT_PROBE_RUN" --output "$run/probe-readiness.json"
fi
.venv/bin/python experiments/textvqa200/gpu_guard.py --output "$run/gpu-assignment.json" --env-file "$run/gpu.env"
source "$run/gpu.env"
nvidia-smi
.venv/bin/python -m pip freeze > "$run/environment.txt"
if [ "$mode" = probe ]; then
  for precision in fp16 fp32; do
    .venv/bin/python experiments/measurement_validity/run.py --mode precision --backend eager --dtype "$precision" --output "$run/precision-${precision}"
    .venv/bin/python experiments/measurement_validity/verify.py "$run/precision-${precision}"
  done
fi
.venv/bin/python experiments/measurement_validity/run.py --mode "$mode" --output "$run/results"
.venv/bin/python experiments/measurement_validity/verify.py "$run/results"
if [ "$mode" = probe ]; then
  .venv/bin/python experiments/measurement_validity/compare_precision.py "$run"
fi
