#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../.."
source /etc/profile.d/modules.sh
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
python -m venv .venv
.venv/bin/python -m pip install --no-cache-dir -r experiments/textvqa20/requirements.lock.txt
# Prebuilt wheel for this exact Python/Torch ABI; compilation belongs in a PBS job.
.venv/bin/python -m pip install --no-cache-dir 'https://github.com/Dao-AILab/flash-attention/releases/download/v2.5.9.post1/flash_attn-2.5.9.post1+cu122torch2.1cxx11abiFALSE-cp311-cp311-linux_x86_64.whl'
.venv/bin/python -m pip check
