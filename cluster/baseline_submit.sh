#!/bin/bash
# Baselines (tools/baseline_build.py -> data/baselines/jobs.jsonl) on the ten Result 2 models, from the code root on a
# login node:
#   LT_SCR=/scratch2/fs1/<allocation>/$USER/lt LT_ACCOUNT=<account> bash cluster/baseline_submit.sh
# 1. CPU job: import the vLLM v0.33.0 GPU image and build a fresh host venv (prep_image.sbatch).
# 2. CPU job: download the ten models at the revisions pinned in configs/models.json (prep_models.sbatch).
# 3. After both: the four GPU models on GPU and the six others on the vLLM CPU backend, as in Result 2
#    (LFM3-1.7B on the nightly CPU image 4fab5a07). Run dirs: baseline (GPU), baseline-s<k> (CPU shards; merge after).
set -euo pipefail
cd "$(dirname "$0")/.."
export LT_ROOT="$PWD" LT_SCR="${LT_SCR:?set LT_SCR to your scratch directory}" LT_IMAGE_TAG=v0.33.0
export LT_VENV="${LT_VENV:-$LT_SCR/venv-cpu-$(date +%Y%m%d)}"
source cluster/env.sh
mkdir -p logs
JOBS=data/baselines/jobs.jsonl
GPU_MODELS=(q38-27b nemo35-30b granite42-30b minicpmv47-fp8)
CPU_MODELS=(minicpm5-2b:2:96G granite42-3b:2:96G granite42-8b:3:128G lfm3-1.7b:2:96G bolt-e4b:4:128G lfm25-24b:4:128G)
SB=(sbatch --parsable -A "$LT_ACCOUNT" -D "$LT_ROOT/logs")

idx=$(python3 -c "
import json, sys
keys = [k for k in json.load(open('configs/models.json')) if not k.startswith('_')]
print(' '.join(str(keys.index(m)) for m in sys.argv[1:]))" "${GPU_MODELS[@]}" "${CPU_MODELS[@]%%:*}")
img=$("${SB[@]}" -p "$LT_CPU_PART" cluster/prep_image.sbatch)
mod=$("${SB[@]}" -p "$LT_CPU_PART" -d "afterok:$img" --export=ALL,LT_INDICES="$idx",LT_PAR=4 cluster/prep_models.sbatch)
echo "image $img  models $mod (registry indices $idx)"

GPU_PLAN=configs/titration_v3r2.json
cons() { python3 -c "import json; print(json.load(open('$GPU_PLAN'))['models']['$1']['constraint'])"; }
for m in "${GPU_MODELS[@]}"; do
  echo "$m $("${SB[@]}" -p "$LT_GPU_PART" -C "$(cons "$m")" -d "afterok:$img:$mod" -J "base-$m" \
    --export=ALL,LT_TMODEL="$m",LT_TJOBS=$JOBS,LT_TRUN=baseline,LT_TPLAN=$GPU_PLAN cluster/titration.sbatch)"
done

CPU_PLAN=configs/titration_v3r2_cpu.json
for spec in "${CPU_MODELS[@]}"; do
  IFS=: read -r m n mem <<<"$spec"
  python3 tools/split_jobs.py "$JOBS" "$n" >/dev/null
  extra=""
  [ "$m" = lfm3-1.7b ] && extra=",LT_SQSH_CPU=$LT_SCR/images/vllm-openai-cpu_nightly-4fab5a07.sqsh"
  for ((s = 0; s < n; s++)); do
    echo "$m s$s $("${SB[@]}" -p "$LT_CPU_PART" -c 64 --mem="$mem" -t 2-00:00:00 \
      -C "zen4|graniterapids|emeraldrapids|cascadelake|icelake" -d "afterok:$mod" -J "base-cpu-$m-s$s" \
      --export=ALL,LT_WALL_S=172800,LT_CPU_KV_GB=16,LT_TMODEL="$m",LT_TJOBS=data/baselines/shards/jobs_${n}way_s$s.jsonl,LT_TRUN=baseline-s$s,LT_TPLAN=$CPU_PLAN$extra \
      cluster/titration_cpu.sbatch)"
  done
done
