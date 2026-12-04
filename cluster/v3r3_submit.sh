#!/bin/bash
# Result 2, the four models that ran on GPU, from the code root on a login node:
#   bash cluster/v3r3_submit.sh
# Granite-30B runs as 3 shards and Qwen3.8 as 2 (separate run directories v3r3-wujur-s<k>, merged after the run);
# Nemotron-Lightning and MiniCPM-V run the whole file in v3r3-wujur. The other six models ran on CPU
# (cluster/v3r3_cpu_submit.sh). Shards: python3 tools/split_jobs.py data/titration_v3r3/wujur.jsonl <n>.
set -euo pipefail
cd "$(dirname "$0")/.."
export LT_ROOT="$PWD" LT_SCR="${LT_SCR:?set LT_SCR to your scratch directory}" LT_IMAGE_TAG=v0.33.0
source cluster/env.sh
PLAN=configs/titration_v3r2.json
S=(sbatch --parsable -A "$LT_ACCOUNT" -D "$LT_ROOT/logs" -p "$LT_GPU_PART")
cons() { python3 -c "import json; print(json.load(open('$PLAN'))['models']['$1']['constraint'])"; }

submit() {  # model jobs run [extra exports]
  "${S[@]}" -C "$(cons "$1")" -J "v3r3-$1-$3" \
    --export=ALL,LT_TMODEL="$1",LT_TJOBS="$2",LT_TRUN="$3",LT_TPLAN=$PLAN${4:+,$4} cluster/titration.sbatch
}

for s in 0 1 2; do echo "granite42-30b s$s $(submit granite42-30b data/titration_v3r3/shards/wujur_3way_s$s.jsonl v3r3-wujur-s$s)"; done
for s in 0 1; do echo "q38-27b s$s $(submit q38-27b data/titration_v3r3/shards/wujur_2way_s$s.jsonl v3r3-wujur-s$s)"; done
for m in nemo35-30b minicpmv47-fp8; do
  echo "$m $(submit $m data/titration_v3r3/wujur.jsonl v3r3-wujur)"
done
