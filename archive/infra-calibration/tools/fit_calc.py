#!/usr/bin/env python3
"""How much model fits on one GPU, and how many titration requests it can hold at once.

For each Hugging Face repo: real checkpoint bytes (sum of the weight files actually served),
KV-cache size per token from config.json (full-attention, sliding-window and MLA layers handled
separately), fixed per-sequence state for linear-attention layers, then

  usable      = GPU memory x gpu_memory_utilization
  kv_budget   = usable - weights - runtime overhead (activations, CUDA graphs, allocator)
  seq_bytes   = ctx x full-layer KV + min(window, ctx) x sliding-layer KV + linear-layer state
  concurrency = kv_budget / seq_bytes          (at the typical and the worst-case context)
  decode cap  = HBM bandwidth / active weight bytes   (one sequence, upper bound)

Overhead is an estimate; vLLM prints the measured KV capacity at startup ("GPU KV cache size"),
and the fit GPU job records it to check this calculator.

  python3 tools/fit_calc.py                      # built-in candidate list, H100 80GB, BF16 KV
  python3 tools/fit_calc.py --kv-bytes 1         # FP8 KV cache
  python3 tools/fit_calc.py --repos Qwen/Qwen3-32B
"""
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request

GIB = 1024**3
H100 = {"name": "H100 80GB HBM3", "mem_gib": 81559 / 1024, "bw_tb_s": 3.35}  # 81559 MiB seen on c2-gpu-002

# (repo, revision, active params B for MoE, total params B when the HF count is wrong for packed weights)
CANDIDATES = [
    ("mistralai/Mistral-Small-3.2-24B-Instruct-2506", "main", None, None),
    ("google/gemma-4-31B-it", "main", None, None),
    ("Qwen/Qwen3-32B", "main", None, None),
    ("Qwen/Qwen3-32B-FP8", "main", None, None),
    ("Qwen/Qwen3-32B-AWQ", "main", None, None),
    ("RedHatAI/Llama-3.3-70B-Instruct-FP8-dynamic", "main", None, None),
    ("RedHatAI/Llama-3.3-70B-Instruct-quantized.w4a16", "main", None, None),
    ("Qwen/Qwen2.5-72B-Instruct", "main", None, None),
    ("Qwen/Qwen2.5-72B-Instruct-AWQ", "main", None, None),
    ("Qwen/Qwen3.6-35B-A3B", "main", 3.0, 35.0),
    ("Qwen/Qwen3.6-35B-A3B-FP8", "main", 3.0, 35.0),
    ("Minachist/Qwen3.6-35B-A3B-INT8-AutoRound", "w8a16-gs128", 3.0, 35.0),
    ("google/gemma-4-26B-A4B-it", "main", 4.0, None),
    ("openai/gpt-oss-20b", "main", 3.6, None),
    ("openai/gpt-oss-120b", "main", 5.1, None),
    ("Qwen/Qwen3-235B-A22B-Instruct-2507-FP8", "main", 22.0, None),
]
SKIP_DIRS = ("original/", "metal/")


def get(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "fit-calc"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def _header(repo: str, rev: str, path: str) -> dict:
    """safetensors JSON header, via two HTTP range reads (8-byte length, then the header)."""
    url = f"https://huggingface.co/{repo}/resolve/{rev}/{path}"

    def rng(a: int, b: int) -> bytes:
        req = urllib.request.Request(url, headers={"User-Agent": "fit-calc", "Range": f"bytes={a}-{b}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()

    n = int.from_bytes(rng(0, 7), "little")
    return json.loads(rng(8, 7 + n))


def weight_bytes(repo: str, rev: str) -> tuple[int, int]:
    """(bytes of the weight files served, bytes of mtp.* tensors that vLLM skips without speculation)."""
    tree = get(f"https://huggingface.co/api/models/{repo}/tree/{rev}?recursive=true")
    files = [f for f in tree if f.get("type") == "file" and not f["path"].startswith(SKIP_DIRS)]
    st = [f for f in files if f["path"].endswith(".safetensors")]
    hf_format = [f for f in st if not f["path"].startswith("consolidated")]
    chosen = hf_format or st  # Mistral repos ship both formats; count one
    total = sum(f.get("size", 0) for f in chosen)
    mtp = 0
    try:
        idx = get(f"https://huggingface.co/{repo}/resolve/{rev}/model.safetensors.index.json")["weight_map"]
        mtp_files = sorted({fn for k, fn in idx.items() if k.startswith("mtp.")})
    except urllib.error.HTTPError:
        mtp_files = [f["path"] for f in chosen] if len(chosen) == 1 else []
    for fn in mtp_files:
        for k, v in _header(repo, rev, fn).items():
            if k.startswith("mtp.") and isinstance(v, dict):
                mtp += v["data_offsets"][1] - v["data_offsets"][0]
    return total, mtp


def text_cfg(cfg: dict) -> dict:
    return cfg.get("text_config") or cfg.get("llm_config") or cfg


def kv_layout(cfg: dict) -> dict:
    """Per-token KV elements by layer kind, plus per-sequence linear-attention state bytes."""
    t = text_cfg(cfg)
    n_layers = t["num_hidden_layers"]
    heads = t.get("num_attention_heads")
    kv_heads = t.get("num_key_value_heads") or heads
    head_dim = t.get("head_dim") or (t["hidden_size"] // heads)
    if t.get("kv_lora_rank"):  # MLA: one compressed latent per token per layer
        return {"full": n_layers * (t["kv_lora_rank"] + t.get("qk_rope_head_dim", 64)), "sliding": 0,
                "window": None, "full_layers": n_layers, "sliding_layers": 0, "linear_layers": 0,
                "state_bytes": 0, "note": "MLA"}
    full = sliding = linear = 0
    types = t.get("layer_types")
    if types:
        for lt in types[:n_layers]:
            if "linear" in lt:
                linear += 1
            elif "sliding" in lt or "local" in lt:
                sliding += 1
            else:
                full += 1
    elif t.get("full_attention_interval"):
        full = n_layers // t["full_attention_interval"]
        linear = n_layers - full
    else:
        full = n_layers
    # Global (full) layers can use their own head count and size (Gemma 4). Gemma 4 marks K==V layers
    # (attention_k_eq_v), but vLLM 0.32 still caches both K and V, so the factor stays 2.
    g_kv = t.get("num_global_key_value_heads") or kv_heads
    g_dim = t.get("global_head_dim") or head_dim
    g_factor = 2
    # Linear-attention (Gated DeltaNet) layers keep a fixed state per sequence instead of per-token KV.
    state = 0
    if linear and t.get("linear_num_value_heads"):
        ssm_b = 4 if str(t.get("mamba_ssm_dtype", "float32")).startswith("float32") else 2
        nv, kd, vd = t["linear_num_value_heads"], t["linear_key_head_dim"], t["linear_value_head_dim"]
        nk = t.get("linear_num_key_heads", nv)
        conv = (2 * nk * kd + nv * vd) * (t.get("linear_conv_kernel_dim", 4) - 1) * 2
        state = linear * (nv * kd * vd * ssm_b + conv)
    return {"full": full * g_factor * g_kv * g_dim, "sliding": sliding * 2 * kv_heads * head_dim,
            "window": t.get("sliding_window"), "full_layers": full, "sliding_layers": sliding,
            "linear_layers": linear, "state_bytes": state, "note": "K=V weights" if t.get("attention_k_eq_v") else ""}


def fits(repo: str, rev: str, active_b: float | None, total_override: float | None, gpu: dict, util: float,
         overhead_gib: float, kv_bytes: float, ctx_typ: int, ctx_max: int) -> dict:
    row: dict = {"repo": repo}
    try:
        info = get(f"https://huggingface.co/api/models/{repo}" + ("" if rev == "main" else f"/revision/{rev}"))
        total_wb, mtp_wb = weight_bytes(repo, rev)
        wb = total_wb - mtp_wb  # what vLLM loads without speculative decoding
        cfg = get(f"https://huggingface.co/{repo}/resolve/{rev}/config.json")
    except urllib.error.HTTPError as e:
        return {**row, "error": f"HTTP {e.code} (gated or missing)"}
    row["gated"] = info.get("gated")
    params = total_override * 1e9 if total_override else (info.get("safetensors") or {}).get("total")
    row["params_b"] = round(params / 1e9, 1) if params else None
    q = cfg.get("quantization_config") or text_cfg(cfg).get("quantization_config") or {}
    row["quant"] = q.get("quant_method") or q.get("format") or "bf16"
    row["weights_gib"] = round(wb / GIB, 1)
    row["mtp_gib"] = round(mtp_wb / GIB, 2)
    lay = kv_layout(cfg)
    parts = [f"{lay['full_layers']} full"]
    if lay["sliding_layers"]:
        parts.append(f"{lay['sliding_layers']} sliding/{lay['window']}")
    if lay["linear_layers"]:
        parts.append(f"{lay['linear_layers']} linear")
    row["attn"] = " + ".join(parts) + (f" ({lay['note']})" if lay["note"] else "")
    usable = gpu["mem_gib"] * util
    kv_budget = usable - wb / GIB - overhead_gib
    row["kv_budget_gib"] = round(kv_budget, 1)
    full_tok, slide_tok = lay["full"] * kv_bytes, lay["sliding"] * kv_bytes
    row["kv_kib_per_token"] = round(full_tok / 1024, 1)
    row["fixed_mib_per_seq"] = round((lay["state_bytes"] + min(lay["window"] or 0, ctx_max) * slide_tok) / 2**20, 1)

    def seq_bytes(ctx: int) -> float:
        return ctx * full_tok + min(lay["window"] or ctx, ctx) * slide_tok + lay["state_bytes"]

    row["fits"] = kv_budget > 0 and seq_bytes(ctx_max) <= kv_budget * GIB
    row["conc_typical"] = int(kv_budget * GIB // seq_bytes(ctx_typ)) if kv_budget > 0 else 0
    row["conc_worst"] = int(kv_budget * GIB // seq_bytes(ctx_max)) if kv_budget > 0 else 0
    if params:
        act = (active_b * 1e9) if active_b else params
        row["decode_cap_tok_s"] = int(gpu["bw_tb_s"] * 1e12 / (wb * act / params))
    return row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos", nargs="*", help="override the candidate list (dense assumed)")
    ap.add_argument("--util", type=float, default=0.92)
    ap.add_argument("--overhead-gib", type=float, default=4.0, help="activations + CUDA graphs + allocator, estimate")
    ap.add_argument("--kv-bytes", type=float, default=2.0, help="2 = BF16 KV cache, 1 = FP8 KV cache")
    ap.add_argument("--ctx-typ", type=int, default=3300, help="typical tokens per request (prompt 1,037 + output 2,250)")
    ap.add_argument("--ctx-max", type=int, default=5400, help="worst case (prompt 1,263 + max_tokens 4,096)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cands = [(r, "main", None, None) for r in a.repos] if a.repos else CANDIDATES
    rows = [fits(r, rev, act, tot, H100, a.util, a.overhead_gib, a.kv_bytes, a.ctx_typ, a.ctx_max)
            for r, rev, act, tot in cands]
    if a.json:
        print(json.dumps(rows, indent=2))
        return 0
    print(f"{H100['name']}: {H100['mem_gib']:.1f} GiB x util {a.util} = {H100['mem_gib'] * a.util:.1f} GiB usable; "
          f"overhead {a.overhead_gib} GiB; KV {'FP8' if a.kv_bytes == 1 else 'BF16'}; ctx typical {a.ctx_typ}, worst {a.ctx_max}")
    hdr = ["repo", "params_b", "quant", "weights_gib", "mtp_gib", "attn", "kv_kib_per_token", "fixed_mib_per_seq",
           "kv_budget_gib", "fits", "conc_typical", "conc_worst", "decode_cap_tok_s", "error"]
    print("| " + " | ".join(hdr) + " |")
    print("|" + "---|" * len(hdr))
    for r in rows:
        print("| " + " | ".join(str(r.get(h, "")) for h in hdr) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
