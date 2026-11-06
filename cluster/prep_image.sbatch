#!/bin/bash
# CPU job: import the vLLM image once into a squashfs file that every GPU job reuses, and build the
# host venv the CPU jobs use (Python 3.12 module + huggingface_hub, transformers).
#SBATCH -J lt-image
#SBATCH -c 8
#SBATCH --mem=200G
#SBATCH -t 01:00:00
#SBATCH -o %x-%j.out
set -euo pipefail
source "${LT_ROOT:-$HOME/lt}/cluster/env.sh"
mkdir -p "$(dirname "$LT_SQSH")" "$ENROOT_CACHE_PATH"
# enroot import stages and unpacks layers under TMPDIR. Node-local /tmp filled up on c2-node-113, and a
# scratch (NFS) TMPDIR produced an image whose /bin/sh was not executable ("enroot-switchroot: failed to
# execute: /bin/sh: Permission denied"), so stage in RAM (/dev/shm); submit with --mem=200G.
export TMPDIR="/dev/shm/lt-${SLURM_JOB_ID:-manual}" ENROOT_TEMP_PATH="/dev/shm/lt-${SLURM_JOB_ID:-manual}"
export ENROOT_CACHE_PATH="/dev/shm/lt-cache-${SLURM_JOB_ID:-manual}"
mkdir -p "$TMPDIR" "$ENROOT_CACHE_PATH"
trap 'rm -rf "$TMPDIR" "$ENROOT_CACHE_PATH"' EXIT

if [ ! -s "$LT_SQSH" ]; then
  part="${LT_SQSH%.sqsh}.part.sqsh"
  rm -f "$part"
  uri="${LT_IMAGE_URI:-docker://vllm/vllm-openai:$LT_IMAGE_TAG}"
  if command -v enroot >/dev/null 2>&1; then
    enroot import -o "$part" "$uri"
  else
    srun --container-image="$uri" --container-save="$part" true
  fi
  mv "$part" "$LT_SQSH"
fi
ls -lh "$LT_SQSH"
if [ ! -x "$LT_VENV/bin/python" ]; then
  command -v module >/dev/null 2>&1 || source /etc/profile.d/modules.sh
  module load python312
  python3.12 -m venv "$LT_VENV"
  "$LT_VENV/bin/pip" install -q --upgrade pip
  "$LT_VENV/bin/pip" install -q huggingface_hub hf_xet transformers jinja2
fi
lt_cpu -c 'import sys, huggingface_hub, transformers; print("venv", sys.version.split()[0], "hub", huggingface_hub.__version__, "transformers", transformers.__version__)'
echo IMAGE-OK
