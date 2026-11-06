#!/bin/bash
# CPU job after the GPU job: summary.md / summary.json for the run (host venv, stdlib only).
#SBATCH -J lt-analyze
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 00:20:00
#SBATCH -o %x-%j.out
set -euo pipefail
source "${LT_ROOT:-$HOME/lt}/cluster/env.sh"
lt_cpu tools/analyze.py "$LT_RESULTS/${LT_RUN:-calib-v1}"
