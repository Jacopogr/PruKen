#!/bin/bash
set -eo pipefail
mode="$1"
case "$mode" in
  probe) count=5 ;;
  explore) count=200 ;;
  *) exit 2 ;;
esac
cd "$PBS_O_WORKDIR"
source /etc/profile.d/modules.sh
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTHONHASHSEED=0
run="artifacts/representation-groups-${mode}-${PBS_JOBID}"
mkdir "$run"
exec > "$run/job.log" 2>&1
mkdir "$run/source"
cp -r experiments/representation_groups "$run/source/"
mkdir "$run/source/group_interactions"
cp experiments/group_interactions/{run.py,protocol.py,manifest.json,verify.py,summarize.py} "$run/source/group_interactions/"
cp experiments/textvqa200/gpu_guard.py "$run/source/"
git rev-parse HEAD > "$run/git-head.txt"
git diff > "$run/source.patch"
sha256sum third_party/information-horizon/llava/model/language_model/modeling_llama_self.py > "$run/upstream.sha256"
.venv/bin/python experiments/textvqa200/gpu_guard.py --output "$run/gpu-assignment.json" --env-file "$run/gpu.env"
source "$run/gpu.env"
nvidia-smi
.venv/bin/python -m pip freeze > "$run/environment.txt"
.venv/bin/python experiments/representation_groups/build_manifest.py --count "$count" --output "$run/manifest.json"
.venv/bin/python experiments/group_interactions/run.py --mode "$mode" --manifest "$run/manifest.json" --output "$run/results"
.venv/bin/python experiments/group_interactions/verify.py "$run/results" --manifest "$run/manifest.json"
.venv/bin/python experiments/group_interactions/summarize.py "$run/results"
