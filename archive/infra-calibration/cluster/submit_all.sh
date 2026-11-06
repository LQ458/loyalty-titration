#!/bin/bash
# Submit a calibration chain from a login node, from the code root ($HOME/lt):
#   image (CPU) -> weights (CPU array) -> preflight (CPU) -> calibration (1 H100, 2 h) -> analysis (CPU)
# CPU jobs start in seconds; the GPU job only enters the queue once the weights are on disk.
#
# Options (environment):
#   LT_CALIB  queue file, default configs/calib.json (e.g. configs/fit.json)
#   LT_RUN    results subdirectory, default calib-v1
#   LT_INDICES models.json key positions to download, space-separated, default: the queue's models
#   LT_AFTER  existing image job id to wait for instead of submitting a new image import
set -euo pipefail
cd "$(dirname "$0")/.."
export LT_ROOT="$PWD"
source cluster/env.sh
export LT_CALIB="${LT_CALIB:-configs/calib.json}" LT_RUN="${LT_RUN:-calib-v1}"

# Weights plus the image do not fit the 47 GB $HOME quota.
case "$LT_SCR" in
  "$HOME"/*) if [ "${LT_ALLOW_HOME:-0}" != 1 ]; then
      echo "LT_SCR=$LT_SCR is under \$HOME (47 GB quota). Set LT_SCR=/scratch2/fs1/<allocation>/\$USER/lt, or LT_ALLOW_HOME=1 with a trimmed models.json." >&2
      exit 2
    fi ;;
esac

# Fail now, not after an hour of downloads, if the account/partition/constraint is wrong.
sbatch --test-only -A "$LT_ACCOUNT" -p "$LT_GPU_PART" cluster/calib.sbatch

# Default downloads: only the models this queue uses (and model directories their flags point at).
[ -n "${LT_INDICES:-}" ] || LT_INDICES=$(python3 tools/queue_models.py "$LT_CALIB")
export LT_INDICES
mkdir -p logs
S=(sbatch --parsable -A "$LT_ACCOUNT" -D "$LT_ROOT/logs")
if [ -n "${LT_AFTER:-}" ]; then
  img="$LT_AFTER"
else
  img=$("${S[@]}" -p "$LT_CPU_PART" cluster/prep_image.sbatch)
fi
mods=$("${S[@]}" -p "$LT_CPU_PART" --dependency=afterany:"$img" cluster/prep_models.sbatch)
chk=$("${S[@]}" -p "$LT_CPU_PART" --dependency=afterany:"$mods" cluster/prep_check.sbatch)
cal=$("${S[@]}" -p "$LT_GPU_PART" -J "lt-${LT_RUN}" --dependency=afterany:"$chk" cluster/calib.sbatch)
ana=$("${S[@]}" -p "$LT_CPU_PART" --dependency=afterany:"$cal" cluster/analyze.sbatch)
echo "queue=$LT_CALIB run=$LT_RUN image=$img models=$mods check=$chk calib=$cal analyze=$ana"
echo "watch: squeue -u \$USER;  results: $LT_RESULTS/$LT_RUN/summary.md"
