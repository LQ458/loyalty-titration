#!/bin/bash
# GPU job: run one titration job file against one model (LT_TMODEL), resumable across requeues.
#   sbatch -A compute2-di2cap -p general-preempt-gpu -C "<constraint>" \
#     --export=ALL,LT_SCR=...,LT_TMODEL=q36-fp8,LT_TJOBS=data/titration_v2/jobs.jsonl,LT_TRUN=v2 cluster/titration.sbatch
# Outputs: $LT_SCR/titration/<LT_TRUN>/<model>/gens.jsonl (scratch; copy back with rsync).
#SBATCH -J lt-titr
#SBATCH --gpus=1
#SBATCH -c 8
#SBATCH --mem=14000M
#SBATCH -t 08:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH -o %x-%j.out
set -uo pipefail
# v3 plans run on the v0.33.0 image even when the submitter did not export LT_IMAGE_TAG (env.sh defaults to v0.32.0 for v2).
case "${LT_TPLAN:-}" in *titration_v3*) export LT_IMAGE_TAG="${LT_IMAGE_TAG:-v0.33.0}" ;; esac
source "${LT_ROOT:-$HOME/lt}/cluster/env.sh"
# LT_TRUN is required so a pilot can never write into (and be resumed by) the full run's directory.
OUT="$LT_SCR/titration/${LT_TRUN:?set LT_TRUN, e.g. pilot or v2}/$LT_TMODEL"
mkdir -p "$OUT" "$VLLM_CACHE_ROOT"
TAG="${SLURM_JOB_ID}_${SLURM_RESTART_COUNT:-0}"
nvidia-smi -q > "$OUT/nvidia_smi_q_$TAG.txt" 2>&1
nvidia-smi --query-gpu=timestamp,index,uuid,name,utilization.gpu,utilization.memory,memory.used,memory.total,power.draw,power.limit \
  --format=csv,nounits -l 5 >> "$OUT/gpu_$TAG.csv" &
MON=$!
trap 'kill $MON 2>/dev/null' EXIT
DEADLINE=$(( $(date +%s) + ${LT_WALL_S:-28800} - 300 ))
echo "job $SLURM_JOB_ID restart ${SLURM_RESTART_COUNT:-0} on $(hostname) model $LT_TMODEL jobs $LT_TJOBS image $LT_SQSH"
srun -c "${SLURM_CPUS_PER_TASK:-8}" --container-image="$LT_SQSH" ${LT_MOUNTS:+--container-mounts="$LT_MOUNTS"} \
  bash -c "cd '$LT_ROOT' && python3 tools/run_jobs.py --jobs '$LT_TJOBS' --model '$LT_TMODEL' --out '$OUT' --plan '${LT_TPLAN:-configs/titration_v2.json}' --deadline $DEADLINE"
rc=$?
echo "run_jobs exit $rc"
exit $rc
