#!/bin/bash
# CPU job: download model weights with the host venv (no container). GPU time is never spent
# downloading. LT_INDICES = models.json key positions (default all), LT_PAR downloads in parallel.
#SBATCH -J lt-models
#SBATCH -c 8
#SBATCH --mem=16G
#SBATCH -t 04:00:00
#SBATCH -o %x-%j.out
set -euo pipefail
source "${LT_ROOT:-$HOME/lt}/cluster/env.sh"
mkdir -p "$LT_MODELS" "$HF_HOME"
df -h "$LT_MODELS"
N=$(python3 -c 'import json; print(sum(1 for k in json.load(open("'"$LT_ROOT"'/configs/models.json")) if not k.startswith("_")))')
IDX="${LT_INDICES:-$(seq -s ' ' 0 $((N - 1)))}"
cd "$LT_ROOT"
printf '%s\n' $IDX | xargs -P "${LT_PAR:-4}" -I{} "$LT_VENV/bin/python" tools/fetch_model.py --index {}
du -sh "$LT_MODELS"/*
