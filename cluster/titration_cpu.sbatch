#!/bin/bash
# CPU job: serve one small model with vLLM's CPU backend and run a job file against it, resumable by job id
# (same runner as titration.sbatch). Image: LT_SQSH_CPU (import with prep_image.sbatch, LT_IMAGE_URI=
# docker://vllm/vllm-openai-cpu:v0.33.0-x86_64). Outputs: $LT_SCR/titration/<LT_TRUN>/<model>/gens.jsonl.
#   sbatch -A compute2-di2cap -p general-preempt-cpu --export=ALL,LT_SCR=...,LT_TMODEL=lfm3-1.7b,\
#     LT_TJOBS=...,LT_TRUN=...,LT_TPLAN=configs/titration_v3_cpu.json cluster/titration_cpu.sbatch
#SBATCH -J lt-cpu
#SBATCH -c 64
#SBATCH --mem=160G
#SBATCH -t 08:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH -o %x-%j.out
set -uo pipefail
source "${LT_ROOT:-$HOME/lt}/cluster/env.sh"
SQSH="${LT_SQSH_CPU:-$LT_SCR/images/vllm_vllm-openai-cpu_v0.33.0-x86_64.sqsh}"
OUT="$LT_SCR/titration/${LT_TRUN:?set LT_TRUN}/${LT_TMODEL:?set LT_TMODEL}"
mkdir -p "$OUT" "$VLLM_CACHE_ROOT"
TAG="${SLURM_JOB_ID}_${SLURM_RESTART_COUNT:-0}"
DEADLINE=$(( $(date +%s) + ${LT_WALL_S:-28800} - 300 ))
# KV cache in host RAM (GiB). Threads are bound to exactly the cores Slurm gave this job: with the default "auto" two jobs on
# one node bound the same cores (OMP "KMP_AFFINITY: syntax error" in server.log), slowed each other, and a model step
# exceeded vLLM's 300 s execute_model RPC timeout (EngineDeadError, 2026-11-06 00:35 on 4 of 12 shards).
export VLLM_CPU_KVCACHE_SPACE="${LT_CPU_KV_GB:-64}" VLLM_EXECUTE_MODEL_TIMEOUT_SECONDS="${VLLM_EXECUTE_MODEL_TIMEOUT_SECONDS:-1800}"
VLLM_CPU_OMP_THREADS_BIND="${VLLM_CPU_OMP_THREADS_BIND:-$(python3 -c '
import os
c = sorted(os.sched_getaffinity(0)); r = []
for x in c:
    if r and x == r[-1][1] + 1: r[-1][1] = x
    else: r.append([x, x])
print(",".join(f"{a}-{b}" if a != b else str(a) for a, b in r))')}"
export VLLM_CPU_OMP_THREADS_BIND="${VLLM_CPU_OMP_THREADS_BIND:-auto}"   # vLLM parses lists like "5,2-4"
echo "cpu bind $VLLM_CPU_OMP_THREADS_BIND"
echo "job $SLURM_JOB_ID restart ${SLURM_RESTART_COUNT:-0} on $(hostname) ($(lscpu | sed -n 's/^Model name: *//p')) model $LT_TMODEL jobs $LT_TJOBS"
srun -c "${SLURM_CPUS_PER_TASK:-64}" --container-image="$SQSH" ${LT_MOUNTS:+--container-mounts="$LT_MOUNTS"} \
  bash -c "cd '$LT_ROOT' && python3 tools/run_jobs.py --jobs '$LT_TJOBS' --model '$LT_TMODEL' --out '$OUT' --plan '${LT_TPLAN:?set LT_TPLAN}' --deadline $DEADLINE" \
  > "$OUT/runner_cpu_$TAG.log" 2>&1
rc=$?
echo "run_jobs exit $rc"
exit $rc
