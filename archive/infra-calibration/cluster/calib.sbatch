#!/bin/bash
# GPU job, 2 h, one H100: run the calibration queue in configs/calib.json.
# Only serving and generation happen here; downloads, checks and analysis run on CPU jobs.
# Host-side monitors (nvidia-smi every second, node load and RAM every 5 s) run outside the container.
#SBATCH -J lt-calib
#SBATCH --gpus=1
#SBATCH -C H100
#SBATCH -c 16
#SBATCH --mem=96G
#SBATCH -t 02:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH -o %x-%j.out
set -uo pipefail
source "${LT_ROOT:-$HOME/lt}/cluster/env.sh"
RUN="$LT_RESULTS/${LT_RUN:-calib-v1}"
mkdir -p "$RUN" "$VLLM_CACHE_ROOT"
TAG="${SLURM_JOB_ID}_${SLURM_RESTART_COUNT:-0}"

nvidia-smi -q > "$RUN/nvidia_smi_q_$TAG.txt" 2>&1
nvidia-smi --query-gpu=timestamp,index,uuid,name,utilization.gpu,utilization.memory,memory.used,memory.total,power.draw,power.limit,clocks.sm,temperature.gpu \
  --format=csv,nounits -lms 1000 >> "$RUN/gpu_$TAG.csv" &
MON=$!
( while sleep 5; do echo "$(date +%s) $(cut -d' ' -f1-3 /proc/loadavg) $(free -m | awk '/Mem:/{print "used_mb="$3, "cache_mb="$6, "avail_mb="$7}')"; done ) >> "$RUN/host_$TAG.log" &
HOSTMON=$!
trap 'kill $MON $HOSTMON 2>/dev/null' EXIT

# No config starts unless it fits before the wall limit (5 min margin for shutdown and copy-out).
DEADLINE=$(( $(date +%s) + ${LT_WALL_S:-7200} - 300 ))
echo "job $SLURM_JOB_ID restart ${SLURM_RESTART_COUNT:-0} on $(hostname) deadline $(date -d @$DEADLINE)"
srun -c "${SLURM_CPUS_PER_TASK:-16}" --container-image="$LT_SQSH" ${LT_MOUNTS:+--container-mounts="$LT_MOUNTS"} \
  bash -c "cd '$LT_ROOT' && python3 tools/calib.py --run-dir '$RUN' --calib '${LT_CALIB:-configs/calib.json}' --deadline $DEADLINE"
echo "calib exit $?"
