#!/bin/bash
set -eo pipefail
mode="$1"
cd "$PBS_O_WORKDIR"
source /etc/profile.d/modules.sh
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTHONHASHSEED=0
run="artifacts/joint-coding-${mode}-${PBS_JOBID}"
mkdir "$run"
exec > "$run/job.log" 2>&1
mkdir "$run/source"
cp -r experiments/joint_coding "$run/source/"
cp experiments/measurement_validity/{run.py,verify.py,engine.py,protocol.py} "$run/source/"
cp experiments/measurement_confirmation/variants.py "$run/source/"
.venv/bin/python -c 'import sys,json; sys.path.insert(0,"experiments/joint_coding"); from check_probe import hashes; print(json.dumps(hashes(),indent=2))' > "$run/source-hashes.json"
git rev-parse HEAD > "$run/git-head.txt"
git diff > "$run/source.patch"
sha256sum third_party/information-horizon/llava/model/language_model/modeling_llama_self.py > "$run/upstream.sha256"
if [ "$mode" = main ]; then
  : "${JOINT_PROBE_RUN:?Need audited all-subset probe}"
  .venv/bin/python experiments/joint_coding/check_probe.py "$JOINT_PROBE_RUN" --output "$run/readiness.json"
fi
.venv/bin/python experiments/textvqa200/gpu_guard.py --output "$run/gpu-assignment.json" --env-file "$run/gpu.env"
source "$run/gpu.env"
nvidia-smi
.venv/bin/python -m pip freeze > "$run/environment.txt"
if [ "$mode" = probe ]; then
  cp experiments/joint_coding/probe_manifest.json "$run/manifest.json"
  .venv/bin/python experiments/measurement_validity/run.py --manifest "$run/manifest.json" --mode calibration --output "$run/results"
  .venv/bin/python experiments/measurement_validity/verify.py --manifest "$run/manifest.json" "$run/results"
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python experiments/joint_coding/analyze.py "$run/results" --manifest "$run/manifest.json" --output "$run/analysis-probe"
else
  cp experiments/joint_coding/manifest.json "$run/manifest.json"
  cp experiments/joint_coding/numerical_manifest.json "$run/numerical_manifest.json"
  .venv/bin/python experiments/measurement_validity/run.py --manifest "$run/manifest.json" --mode calibration --output "$run/results"
  .venv/bin/python experiments/measurement_validity/verify.py --manifest "$run/manifest.json" "$run/results"
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python experiments/joint_coding/analyze.py "$run/results" --manifest "$run/manifest.json" --output "$run/analysis-main"
  for precision in fp16 fp32; do
    .venv/bin/python experiments/measurement_validity/run.py --manifest "$run/numerical_manifest.json" --mode calibration --dtype "$precision" --backend eager --output "$run/${precision}-eager"
    .venv/bin/python experiments/measurement_validity/verify.py --manifest "$run/numerical_manifest.json" "$run/${precision}-eager"
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python experiments/joint_coding/analyze.py "$run/${precision}-eager" --manifest "$run/numerical_manifest.json" --output "$run/analysis-${precision}-eager"
  done
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python experiments/joint_coding/compare_numerics.py "$run"
fi
