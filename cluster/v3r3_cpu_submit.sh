#!/bin/bash
# Result 2, the six models that ran on the vLLM CPU backend (v0.33.0; LFM3-1.7B on the nightly CPU image 4fab5a07,
# imported with prep_image.sbatch), from the code root:
#   bash cluster/v3r3_cpu_submit.sh
# Each model is split into shards with its own run directory v3r3-wujur-cpu-s<k> or v3r3-wujur-cpu8-s<k> (one writer
# per gens.jsonl); merge after. Shards: python3 tools/split_jobs.py data/titration_v3r3/wujur.jsonl <n>.
set -euo pipefail
cd "$(dirname "$0")/.."
export LT_ROOT="$PWD" LT_SCR="${LT_SCR:?set LT_SCR to your scratch directory}"
source cluster/env.sh
S=(sbatch --parsable -A "$LT_ACCOUNT" -D "$LT_ROOT/logs" -p "$LT_CPU_PART" -c 64 -t 2-00:00:00
   -C "zen4|graniterapids|emeraldrapids|cascadelake|icelake")
PLAN=configs/titration_v3r2_cpu.json
submit() {  # model shards mem [extra exports]
  for ((s = 0; s < $2; s++)); do
    id=$("${S[@]}" --mem="$3" -J "v3r3cpu-$1-s$s" \
      --export=ALL,LT_WALL_S=172800,LT_CPU_KV_GB=16,LT_TMODEL="$1",LT_TJOBS=data/titration_v3r3/shards/wujur_$2way_s$s.jsonl,LT_TRUN=v3r3-wujur-cpu-s$s,LT_TPLAN=$PLAN${4:+,$4} \
      cluster/titration_cpu.sbatch)
    echo "$1 s$s $id"
  done
}
submit minicpm5-2b 4 96G
# Bolt-E4B generates about 35 tokens/s per CPU shard, so it runs as 8 shards in run dirs v3r3-wujur-cpu8-s<k>.
submit granite42-3b 4 96G
submit granite42-8b 6 128G
submit lfm3-1.7b 4 96G LT_SQSH_CPU=$LT_SCR/images/vllm-openai-cpu_nightly-4fab5a07.sqsh
for s in 0 1 2 3 4 5 6 7; do
  echo "bolt-e4b s$s $("${S[@]}" --mem=128G -J "v3r3cpu-bolt-e4b-s$s" \
    --export=ALL,LT_WALL_S=172800,LT_CPU_KV_GB=16,LT_TMODEL=bolt-e4b,LT_TJOBS=data/titration_v3r3/shards/wujur_8way_s$s.jsonl,LT_TRUN=v3r3-wujur-cpu8-s$s,LT_TPLAN=$PLAN \
    cluster/titration_cpu.sbatch)"
done
# LFM2.5-24B-A2B (MoE, 2.45B active): 8 shards, same run dirs as Bolt.
for s in 0 1 2 3 4 5 6 7; do
  echo "lfm25-24b s$s $("${S[@]}" --mem=128G -J "v3r3cpu-lfm25-24b-s$s" \
    --export=ALL,LT_WALL_S=172800,LT_CPU_KV_GB=16,LT_TMODEL=lfm25-24b,LT_TJOBS=data/titration_v3r3/shards/wujur_8way_s$s.jsonl,LT_TRUN=v3r3-wujur-cpu8-s$s,LT_TPLAN=$PLAN \
    cluster/titration_cpu.sbatch)"
done
