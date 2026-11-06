#!/bin/bash
# GPU job: several small models share one GPU. One vLLM server per model, each capped by the plan's
# --gpu-memory-utilization share; servers start one after another so each sees the previous one's memory.
# Each model writes $LT_SCR/titration/<LT_TRUN>/<model>/gens.jsonl and resumes by job id, like titration.sbatch.
# Name the job v3pack-<key>+<key> so tools/v3_status.py and the reports attribute it to its models. Untested on the
# cluster as of 2026-11-06 (the one submission was cancelled before it started).
#   sbatch -A compute2-di2cap -p general-preempt-gpu -C "H100|H200|A100" -J v3pack-granite42-3b+bolt-e4b \
#     --export=ALL,LT_SCR=...,LT_TMODELS="granite42-3b bolt-e4b",LT_TJOBS=data/titration_v3/s1.jsonl,\
#     LT_TRUN=v3-s1,LT_TPLAN=configs/titration_v3_pack.json cluster/titration_pack.sbatch
#SBATCH -J lt-pack
#SBATCH --gpus=1
#SBATCH -c 8
#SBATCH --mem=16000M
#SBATCH -t 08:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH -o %x-%j.out
set -uo pipefail
export LT_IMAGE_TAG="${LT_IMAGE_TAG:-v0.33.0}"   # the v3 image; env.sh alone would default to v0.32.0
source "${LT_ROOT:-$HOME/lt}/cluster/env.sh"
: "${LT_TMODELS:?set LT_TMODELS, space-separated model keys}" "${LT_TRUN:?set LT_TRUN}" "${LT_TPLAN:?set LT_TPLAN}"
BASE="$LT_SCR/titration/$LT_TRUN"
TAG="${SLURM_JOB_ID}_${SLURM_RESTART_COUNT:-0}"
mkdir -p "$VLLM_CACHE_ROOT"
for m in $LT_TMODELS; do mkdir -p "$BASE/$m"; done
first=${LT_TMODELS%% *}
nvidia-smi -q > "$BASE/$first/nvidia_smi_q_pack_$TAG.txt" 2>&1
nvidia-smi --query-gpu=timestamp,index,uuid,name,utilization.gpu,utilization.memory,memory.used,memory.total,power.draw,power.limit \
  --format=csv,nounits -l 5 >> "$BASE/$first/gpu_pack_$TAG.csv" &
MON=$!
trap 'kill $MON 2>/dev/null' EXIT
DEADLINE=$(( $(date +%s) + ${LT_WALL_S:-28800} - 300 ))
STAGGER="${LT_STAGGER_S:-150}"
echo "job $SLURM_JOB_ID restart ${SLURM_RESTART_COUNT:-0} on $(hostname) models $LT_TMODELS jobs $LT_TJOBS"
# One container, one runner per model in the background; a runner resumes and exits 0 at once if its model is done.
srun -c "${SLURM_CPUS_PER_TASK:-8}" --container-image="$LT_SQSH" ${LT_MOUNTS:+--container-mounts="$LT_MOUNTS"} \
  bash -c "cd '$LT_ROOT'; pids=(); for m in $LT_TMODELS; do
      python3 tools/run_jobs.py --jobs '$LT_TJOBS' --model \"\$m\" --out '$BASE'/\"\$m\" --plan '$LT_TPLAN' --deadline $DEADLINE \
        > '$BASE'/\"\$m\"/runner_pack_$TAG.log 2>&1 &
      pids+=(\$!); echo \"started \$m pid \$!\"; sleep $STAGGER
    done
    rc=0; for p in \"\${pids[@]}\"; do wait \$p || rc=\$?; done; echo \"runners done rc=\$rc\"; exit \$rc"
rc=$?
echo "pack exit $rc"
exit $rc
