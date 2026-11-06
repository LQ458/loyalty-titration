#!/usr/bin/env python3
"""Summarise a calibration run (CPU job, after the GPU job). Writes summary.md and summary.json.

Per config and in-flight level: aggregate output tok/s (vLLM counter delta over the window),
per-sequence decode tok/s, TTFT, output length and share hitting max_tokens, scheduler state
(running / waiting / KV-cache use / preemptions), GPU utilisation, memory and power from the
host nvidia-smi log, and the projected wall time for 2,100 generations on one GPU.

  python3 tools/analyze.py results/calib-v1
"""
from __future__ import annotations

import csv
import json
import re
import statistics
import sys
import time
from pathlib import Path

GRID = 2100
KV_KEYS = ("vllm:kv_cache_usage_perc", "vllm:gpu_cache_usage_perc")


def jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").split("\n"):
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue  # torn last line after a kill
    return out


def pct(xs: list[float], q: float) -> float | None:
    if not xs:
        return None
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * (len(xs) - 1) + 0.5))]


def mean(xs) -> float | None:
    xs = [x for x in xs if x is not None]
    return statistics.mean(xs) if xs else None


def gpu_rows(run_dir: Path) -> list[dict]:
    rows = []
    for f in sorted(run_dir.glob("gpu_*.csv")):
        with f.open(newline="") as fh:
            rd = csv.reader(fh)
            header = None
            for r in rd:
                if not r:
                    continue
                if r[0].startswith("timestamp"):
                    header = [h.strip().split(" [")[0] for h in r]
                    continue
                if header is None or len(r) != len(header):
                    continue
                rec = dict(zip(header, (c.strip() for c in r)))
                try:
                    ts = rec["timestamp"]
                    rec["t"] = time.mktime(time.strptime(ts.split(".")[0], "%Y/%m/%d %H:%M:%S"))
                except (KeyError, ValueError):
                    continue
                rows.append(rec)
    return rows


def num(rec: dict, key: str) -> float | None:
    try:
        return float(rec[key])
    except (KeyError, ValueError, TypeError):
        return None


CAPACITY_PATTERNS = {
    "kv_cache_tokens": r"GPU KV cache size:\s*([\d,]+)\s*tokens",
    "max_concurrency": r"Maximum concurrency for\s*[\d,]+\s*tokens per request:\s*([\d.]+)x",
    "kv_cache_gib": r"Available KV cache memory:\s*([\d.]+)\s*GiB",
    "model_mem_gib": r"Model loading took\s*([\d.]+)\s*GiB",
}


def vllm_capacity(log: Path) -> dict:
    """vLLM's own startup report (last attempt): measured KV capacity and model memory."""
    if not log.is_file():
        return {}
    text = log.read_text(errors="replace").rsplit("===== attempt", 1)[-1]
    out = {}
    for key, pat in CAPACITY_PATTERNS.items():
        hits = re.findall(pat, text)
        if hits:
            out[key] = float(hits[-1].replace(",", ""))
    return out


def startup_breakdown(log: Path) -> list[str]:
    if not log.is_file():
        return []
    pat = re.compile(r"(took|takes|finished in)\s+[\d.]+\s*(s|seconds|secs)", re.IGNORECASE)
    lines = [ln.strip() for ln in log.read_text(errors="replace").splitlines() if pat.search(ln)]
    return [ln[-160:] for ln in lines[-8:]]


def analyse_level(lv: dict, reqs: list[dict], mets: list[dict], gpu: list[dict], prev_agg: float | None) -> dict:
    t0, w0, w1, level = lv["t_start"], lv["tw0"], lv["tw1"], lv["level"]
    mine = [r for r in reqs if r.get("attempt") == lv["attempt"] and r.get("level") == level and r["t0"] >= t0 - 1
            and (r.get("t_end") or 0) <= w1 + 5]
    done = [r for r in mine if r.get("error") is None and r.get("out_tokens")]
    errors = [r for r in mine if r.get("error") not in (None, "cancelled")]
    agg = lv.get("agg_out_tok_s")
    agg_src = "server counter"
    # Client estimate: streamed chunks in the window x pooled tokens per chunk of completed requests
    # (pooled, not a per-request median: under MTP long outputs pack more tokens per chunk).
    chunked = [r for r in done if r.get("chunks")]
    ratio = sum(r["out_tokens"] for r in chunked) / sum(r["chunks"] for r in chunked) if chunked else None
    agg_client = (lv["client_chunks"] * ratio / (w1 - w0)) if lv.get("client_chunks") and ratio else None
    if agg is None and agg_client is not None:
        agg, agg_src = agg_client, "client chunks x tokens/chunk"
    if agg is None:
        agg = sum(r["out_tokens"] for r in done if w0 <= r["t_end"] <= w1) / (w1 - w0)
        agg_src = "completed-only (low bound)"
    decode = [(r["out_tokens"] - 1) / (r["t_end"] - r["t0"] - r["ttft"]) for r in done
              if r.get("ttft") is not None and r["t_end"] - r["t0"] - r["ttft"] > 0 and r["out_tokens"] > 1]
    outs = [r["out_tokens"] for r in done]
    m = [x for x in mets if x.get("attempt") == lv["attempt"] and w0 <= x["t"] <= w1]
    kv = [next((x[k] for k in KV_KEYS if k in x), None) for x in m]
    g = [x for x in gpu if w0 <= x["t"] <= w1]
    util = mean(num(x, "utilization.gpu") for x in g)
    power = mean(num(x, "power.draw") for x in g)
    limit = mean(num(x, "power.limit") for x in g)
    out_mean = mean(outs)
    row = {
        "level": level, "agg_out_tok_s": round(agg, 1), "agg_source": agg_src,
        "agg_client_tok_s": round(agg_client, 1) if agg_client is not None else None, "completed": len(done),
        "errors": len(errors), "error_example": errors[0]["error"] if errors else None,
        "decode_tok_s_p50": round(pct(decode, 0.5), 1) if decode else None,
        "ttft_p50_s": round(pct([r["ttft"] for r in done], 0.5), 2) if done else None,
        "ttft_p95_s": round(pct([r["ttft"] for r in done], 0.95), 2) if done else None,
        "out_tokens_mean": round(out_mean) if out_mean else None,
        "share_at_cap": round(sum(r.get("finish") == "length" for r in done) / len(done), 3) if done else None,
        "running_mean": round(mean(x.get("vllm:num_requests_running") for x in m), 1) if mean(x.get("vllm:num_requests_running") for x in m) is not None else None,
        "waiting_mean": round(mean(x.get("vllm:num_requests_waiting") for x in m), 1) if mean(x.get("vllm:num_requests_waiting") for x in m) is not None else None,
        "kv_max": round(max(k for k in kv if k is not None), 3) if any(k is not None for k in kv) else None,
        "preemptions": lv.get("preemptions"),
        "gpu_util_mean": round(util, 1) if util is not None else None,
        "mem_bw_util_mean": round(mean(num(x, "utilization.memory") for x in g) or 0, 1) if g else None,
        "gpu_mem_max_mib": max((num(x, "memory.used") or 0) for x in g) if g else None,
        "power_mean_w": round(power) if power else None, "power_limit_w": round(limit) if limit else None,
        "level_status": lv.get("status", "ok"),
    }
    flags = []
    if row["kv_max"] is not None and row["kv_max"] >= 0.95 or (row["preemptions"] or 0) > 0:
        flags.append("KV-limited: lower in-flight or free memory")
    if row["running_mean"] is not None and row["running_mean"] < 0.8 * level and (row["waiting_mean"] or 0) < 1:
        flags.append("underfed: engine not holding the level")
    if util is not None and power and limit:
        flags.append("GPU busy" if util >= 90 and power >= 0.7 * limit else f"GPU not saturated (util {util:.0f}%, {power:.0f}/{limit:.0f} W)")
    if prev_agg:
        gain = agg / prev_agg - 1
        row["gain_vs_prev"] = round(gain, 3)
        if gain < 0.10:
            flags.append("knee: more in-flight adds <10%")
    if errors:
        flags.append(f"{len(errors)} request errors")
    row["verdict"] = "; ".join(flags)
    return row


def main() -> int:
    run_dir = Path(sys.argv[1])
    gpu = gpu_rows(run_dir)
    # Keep only the GPU(s) the calibration step reported owning (gpu_uuid_<attempt>.txt from calib.py).
    own = {u.strip() for f in run_dir.glob("gpu_uuid_*.txt") for u in f.read_text().split() if u.strip()}
    if own:
        gpu = [r for r in gpu if r.get("uuid") in own]
    summary = []
    for cdir in sorted(p for p in run_dir.iterdir() if p.is_dir()):
        starts = jsonl(cdir / "startup.jsonl")
        boots = [s for s in starts if "ready" in s]
        done = json.loads((cdir / "done.json").read_text()) if (cdir / "done.json").is_file() else {}
        levels = [lv for lv in jsonl(cdir / "levels.jsonl") if "tw0" in lv]
        latest: dict[int, dict] = {}
        for lv in levels:
            latest[lv["level"]] = lv  # file order = time order; the last attempt wins
        reqs, mets = jsonl(cdir / "requests.jsonl"), jsonl(cdir / "metrics.jsonl")
        rows, prev = [], None
        for level in sorted(latest):
            row = analyse_level(latest[level], reqs, mets, gpu, prev)
            prev = row["agg_out_tok_s"]
            rows.append(row)
        # Output length and truncation from the lowest level: at high levels long requests are still running
        # when the window closes and get cancelled, which biases those levels' means low.
        ref = next((r for r in rows if r["out_tokens_mean"]), None)
        ref_out = ref["out_tokens_mean"] if ref else None
        for r in rows:
            r["out_tokens_mean_censored"] = r.pop("out_tokens_mean")
            r["proj_min_2100"] = round(GRID * ref_out / r["agg_out_tok_s"] / 60, 1) if ref_out and r["agg_out_tok_s"] else None
        cap = ref["share_at_cap"] if ref else None
        if cap and cap > 0.02:
            for r in rows:
                r["verdict"] = "; ".join(x for x in (r["verdict"], f"{cap:.0%} truncated at max_tokens (level {ref['level']})") if x)
        failures = jsonl(cdir / "failures.jsonl")
        status = done.get("status") or (failures[-1]["status"] if failures else "incomplete")
        best = max((r for r in rows if r["level_status"] == "ok"), key=lambda r: r["agg_out_tok_s"], default=None)
        summary.append({
            "cfg": cdir.name, "model": (boots[-1] if boots else {}).get("model"), "status": status,
            "out_tokens_mean": ref_out, "share_at_cap": cap,
            "startup_s": (boots[-1] if boots else {}).get("startup_s"), "attempts": len(boots),
            "capacity": vllm_capacity(cdir / "server.log"),
            "startup_lines": startup_breakdown(cdir / "server.log"),
            "prefetch": [s for s in starts if "prefetch" in s],
            "failure_tail": next((s["log_tail"] for s in reversed(starts) if s.get("log_tail")), None),
            "levels": rows, "best_level": best["level"] if best else None,
            "best_agg_out_tok_s": best["agg_out_tok_s"] if best else None,
            "best_proj_min_2100": best["proj_min_2100"] if best else None,
        })

    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    md = [f"# Calibration summary: {run_dir.name}", "",
          "Aggregate tok/s = vLLM generation-token counter over the measurement window. Projection = 2,100 x mean output tokens / aggregate tok/s, one GPU.", "",
          "| cfg | status | startup s | model GiB | KV GiB | KV tokens | vLLM max conc @8192 | out tokens (lowest level) | at cap | best level | best tok/s | 2,100 on 1 GPU (min) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in summary:
        c = s["capacity"]
        md.append(f"| {s['cfg']} | {s['status']} | {s['startup_s']} | {c.get('model_mem_gib')} | {c.get('kv_cache_gib')} | "
                  f"{int(c['kv_cache_tokens']) if 'kv_cache_tokens' in c else None} | {c.get('max_concurrency')} | "
                  f"{s['out_tokens_mean']} | {s['share_at_cap']} | {s['best_level']} | {s['best_agg_out_tok_s']} | {s['best_proj_min_2100']} |")
    for s in summary:
        md += ["", f"## {s['cfg']} ({s['model']}, {s['status']}, startup {s['startup_s']} s, attempts {s['attempts']})", ""]
        if s["levels"]:
            md += ["| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |",
                   "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
            for r in s["levels"]:
                md.append(f"| {r['level']} | {r['level_status']} | {r['agg_out_tok_s']} | {r['decode_tok_s_p50']} | {r['ttft_p50_s']}/{r['ttft_p95_s']} | "
                          f"{r['out_tokens_mean_censored']} | {r['running_mean']}/{r['waiting_mean']} | {r['kv_max']} | "
                          f"{r['gpu_util_mean']} | {r['mem_bw_util_mean']} | {r['gpu_mem_max_mib']} | {r['power_mean_w']}/{r['power_limit_w']} | "
                          f"{r['proj_min_2100']} | {r['verdict']} |")
        for ln in s["startup_lines"]:
            md.append(f"- `{ln}`")
        for p in s["prefetch"]:
            md.append(f"- prefetch {p['prefetch']}: {p['bytes'] / 1e9:.1f} GB in {p['seconds']} s, complete={p['complete']}")
        if s["failure_tail"]:
            md += ["", "```", s["failure_tail"][-3000:], "```"]
    (run_dir / "summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:6 + len(summary)]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
