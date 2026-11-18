#!/bin/bash
set -eo pipefail
cd "$PBS_O_WORKDIR"
source /etc/profile.d/modules.sh
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTHONHASHSEED=0
run="artifacts/joint-cases-${PBS_JOBID}"
mkdir "$run"
exec > "$run/job.log" 2>&1
mkdir "$run/source"
cp -r experiments/joint_coding/case_followup "$run/source/"
cp experiments/measurement_validity/{run.py,verify.py,engine.py,protocol.py} "$run/source/"
cp experiments/joint_coding/{analyze.py,effects.py} "$run/source/"
cp experiments/measurement_confirmation/variants.py "$run/source/"
cp experiments/joint_coding/case_followup/manifest.json "$run/manifest.json"
sha256sum "$run/source/"*.py "$run/manifest.json" > "$run/source-hashes.txt"
git rev-parse HEAD > "$run/git-head.txt"
git diff > "$run/source.patch"
.venv/bin/python experiments/joint_coding/case_followup/check.py --output "$run/readiness.json"
.venv/bin/python experiments/textvqa200/gpu_guard.py --output "$run/gpu-assignment.json" --env-file "$run/gpu.env"
source "$run/gpu.env"
nvidia-smi
.venv/bin/python -m pip freeze > "$run/environment.txt"
for precision in fp16 fp32; do
  .venv/bin/python experiments/measurement_validity/run.py --manifest "$run/manifest.json" --mode calibration --dtype "$precision" --backend eager --output "$run/${precision}-eager"
  .venv/bin/python experiments/measurement_validity/verify.py --manifest "$run/manifest.json" "$run/${precision}-eager"
done
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python experiments/joint_coding/case_followup/analysis.py --manifest "$run/manifest.json" --original artifacts/joint-coding-main-541535.hpc3-head1.unitn.it/results/conditions.jsonl --run "$run"
