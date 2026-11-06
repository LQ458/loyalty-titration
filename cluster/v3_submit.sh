#!/bin/bash
# Loyalty Titration v3, Stage 0 + Stage 1, from a login node in the code root ($HOME/lt):
#   image v0.33.0 (CPU) -> download the 10 v3 models (CPU) -> render check (CPU, Stage 0)
#   -> GPU: smallest decisive check (q38-27b, granite42-3b; data/titration_v3/s1_check.jsonl), then full Stage 1
#      (data/titration_v3/s1.jsonl) for all 10 models, submitted HELD: release with `scontrol release <ids>` only after
#      the check outputs have been read (plan section 9). Free partitions; jobs requeue on preemption and resume by id.
#   LT_SCR=/scratch2/fs1/di2cap/$USER/lt bash cluster/v3_submit.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export LT_ROOT="$PWD" LT_IMAGE_TAG="${LT_IMAGE_TAG:-v0.33.0}"
export LT_SCR="${LT_SCR:-/scratch2/fs1/di2cap/$USER/lt}"
source cluster/env.sh
export LT_TPLAN=configs/titration_v3.json LT_TRUN=v3-s1
mkdir -p logs
S=(sbatch --parsable -A "$LT_ACCOUNT" -D "$LT_ROOT/logs")

MODELS=$(python3 -c 'import json; print(" ".join(json.load(open("configs/titration_v3.json"))["models"]))')
LT_INDICES=$(python3 -c '
import json, sys
keys = [k for k in json.load(open("configs/models.json")) if not k.startswith("_")]
v3 = json.load(open("configs/titration_v3.json"))["models"]
print(" ".join(str(keys.index(k)) for k in v3))')
export LT_INDICES

if [ -s "$LT_SQSH" ]; then img=""; else img=$("${S[@]}" -p "$LT_CPU_PART" cluster/prep_image.sbatch); fi
mods=$("${S[@]}" -p "$LT_CPU_PART" ${img:+--dependency=afterok:$img} cluster/prep_models.sbatch)
rnd=$("${S[@]}" -p "$LT_CPU_PART" --dependency=afterok:"$mods" cluster/v3_render.sbatch)
dep="afterok:$rnd${img:+:$img}"
echo "image=${img:-present} models=$mods render=$rnd (indices $LT_INDICES)"

for m in $MODELS; do
  cons=$(python3 -c "import json; print(json.load(open('configs/titration_v3.json'))['models']['$m']['constraint'])")
  first="$dep"
  case "$m" in q38-27b|granite42-3b)
    chk=$("${S[@]}" -p "$LT_GPU_PART" -C "$cons" -J "v3chk-$m" --dependency="$dep" \
          --export=ALL,LT_TMODEL="$m",LT_TJOBS=data/titration_v3/s1_check.jsonl cluster/titration.sbatch)
    echo "check $m=$chk"
    first="afterany:$chk" ;;
  esac
  j=$("${S[@]}" --hold -p "$LT_GPU_PART" -C "$cons" -J "v3s1-$m" --dependency="$first" \
      --export=ALL,LT_TMODEL="$m",LT_TJOBS=data/titration_v3/s1.jsonl cluster/titration.sbatch)
  echo "stage1 $m=$j"
done
echo "watch: squeue -u \$USER;  outputs: $LT_SCR/titration/$LT_TRUN/<model>/gens.jsonl;  render: $LT_RESULTS/v3_render/"
