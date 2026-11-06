#!/bin/bash
# CPU job (Stage 0): render v3 prompts with every model's chat template; fails if the loyalty, persona, overlay or brief
# does not reach the prompt in channel C1 or C3. Results: $LT_RESULTS/v3_render/.
#SBATCH -J lt-v3-render
#SBATCH -c 4
#SBATCH --mem=32G
#SBATCH -t 01:00:00
#SBATCH -o %x-%j.out
set -euo pipefail
source "${LT_ROOT:-$HOME/lt}/cluster/env.sh"
lt_cpu tools/v3_render_check.py
