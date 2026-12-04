# Shared settings for every job. Source from the code root: `source cluster/env.sh`.
# LT_ROOT holds code and results (persistent $HOME, small). LT_SCR holds the image, weights and
# compile cache (tens to hundreds of GB): point it at /scratch2/fs1/<allocation>/$USER/lt when that
# exists (28-day purge is fine: everything there is re-downloadable).

export LT_ACCOUNT="${LT_ACCOUNT:?set LT_ACCOUNT to your Slurm account}"
export LT_GPU_PART="${LT_GPU_PART:-general-preempt-gpu}"
export LT_CPU_PART="${LT_CPU_PART:-general-preempt-cpu}"
export LT_ROOT="${LT_ROOT:-$HOME/lt}"
export LT_SCR="${LT_SCR:-$LT_ROOT/work}"
export LT_IMAGE_TAG="${LT_IMAGE_TAG:-v0.32.0}"                  # vllm/vllm-openai stable tag (Docker Hub, 2026-10-18)
export LT_IMAGE_URI="${LT_IMAGE_URI:-docker://vllm/vllm-openai:$LT_IMAGE_TAG}"
# One squashfs per image URI, so a TRT-LLM import never lands on (or is skipped because of) the vLLM file.
_lt_img="${LT_IMAGE_URI#docker://}"
export LT_SQSH="${LT_SQSH:-$LT_SCR/images/${_lt_img//[^A-Za-z0-9._-]/_}.sqsh}"
unset _lt_img
export LT_MODELS="$LT_SCR/models"
export LT_RESULTS="$LT_ROOT/results"
export HF_HOME="$LT_SCR/hf"
export VLLM_CACHE_ROOT="$LT_SCR/vllm_cache"                    # torch.compile / CUDA graph cache survives requeues
export ENROOT_CACHE_PATH="$LT_SCR/enroot-cache"
export HF_TOKEN_FILE="$HOME/.hf_token"                          # optional, chmod 600; only gated models need it

# $HOME is mounted automatically; mount the scratch tree when it lives elsewhere.
LT_MOUNTS=""
case "$LT_SCR" in "$HOME"/*) ;; *) LT_MOUNTS="$LT_SCR:$LT_SCR" ;; esac
export LT_MOUNTS

# CPU jobs (downloads, preflight, analysis) run on the host with this venv, not in the vLLM image:
# each container start unpacks the 22 GB image into node-local /var/lib/enroot (5-9 min, and
# parallel starts on one node ran it out of space on 2026-11-01).
export LT_VENV="${LT_VENV:-$LT_SCR/venv-cpu}"
lt_cpu() {
  (cd "$LT_ROOT" && "$LT_VENV/bin/python" "$@")
}

# Run a command inside the vLLM image (one container step). Pyxis passes the job environment through.
# The image sets NVIDIA_VISIBLE_DEVICES=all, so on CPU-only nodes enroot's NVIDIA hook fails
# ("nvml error: driver not loaded"); without a GPU allocation, tell the hook there is none.
lt_in_container() {
  local nv=()
  [ -z "${SLURM_JOB_GPUS:-}${CUDA_VISIBLE_DEVICES:-}" ] && nv=(NVIDIA_VISIBLE_DEVICES=void)
  env ${nv[@]+"${nv[@]}"} srun --overlap --container-image="$LT_SQSH" ${LT_MOUNTS:+--container-mounts="$LT_MOUNTS"} \
       bash -c "cd '$LT_ROOT' && $*"
}
