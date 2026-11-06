#!/bin/bash
# CPU job: tokenizer / chat-template / prompt-length / sampling-default check for every model (host venv).
#SBATCH -J lt-check
#SBATCH -c 8
#SBATCH --mem=32G
#SBATCH -t 00:30:00
#SBATCH -o %x-%j.out
set -euo pipefail
source "${LT_ROOT:-$HOME/lt}/cluster/env.sh"
lt_cpu tools/check_models.py
