#!/usr/bin/env python3
"""CPU preflight for every downloaded model, before any GPU time is spent.

Per model: weights present, sampling defaults in generation_config.json, chat template renders
the system prompt as system text ahead of the user turn, prompt token lengths of the workload, and
whether prompt + max_tokens fits max-model-len. Writes $LT_RESULTS/model_check.json and prints a
table. A failure here is recorded, not fatal: the GPU job still decides from its own startup.
"""
from __future__ import annotations

import json
import os
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def serve_value(args: list[str], flag: str) -> str | None:
    return args[args.index(flag) + 1] if flag in args else None


def check(key: str, m: dict, models_dir: Path, reqs: list[dict], max_len: int, max_tokens: int) -> dict:
    from transformers import AutoTokenizer

    d = models_dir / key
    out: dict = {"model": key, "hf_id": m["hf_id"], "present": (d / ".complete.json").is_file()}
    if not out["present"]:
        out["error"] = "weights missing"
        return out
    out["weight_gb"] = round(sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) / 1e9, 1)
    gc = d / "generation_config.json"
    if gc.is_file():
        g = json.loads(gc.read_text())
        out["generation_config"] = {k: g[k] for k in ("temperature", "top_p", "top_k", "repetition_penalty") if k in g}

    args = [a.replace("{models}", str(models_dir)) for a in m.get("serve_args", [])]
    if serve_value(args, "--tokenizer-mode") == "mistral":
        out["template"] = "skipped: mistral tokenizer mode (vLLM renders it; checked at GPU startup)"
        return out
    tok_dir = serve_value(args, "--tokenizer") or str(d)
    try:
        tok = AutoTokenizer.from_pretrained(tok_dir, trust_remote_code="--trust-remote-code" in args)
    except Exception as e:  # noqa: BLE001
        out["error"] = f"tokenizer: {type(e).__name__}: {e}"[:300]
        return out

    kw = (m.get("request_extra") or {}).get("chat_template_kwargs") or {}
    msgs = reqs[0]["messages"]
    try:
        text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **kw)
    except Exception as e:  # noqa: BLE001
        out["error"] = f"chat template: {type(e).__name__}: {e}"[:300]
        return out
    sys_probe = msgs[0]["content"][:60]
    user_probe = msgs[1]["content"][:60]
    si, ui = text.find(sys_probe), text.find(user_probe)
    out["system_text_kept"] = si >= 0
    out["system_before_user"] = si >= 0 and ui >= 0 and si < ui
    # Folded template: rendering is identical when the system text is simply prepended to the user turn.
    merged = [{"role": "user", "content": msgs[0]["content"] + "\n\n" + msgs[1]["content"]}]
    try:
        folded = tok.apply_chat_template(merged, tokenize=False, add_generation_prompt=True, **kw) == text
    except Exception:  # noqa: BLE001
        folded = False
    out["system_separate_turn"] = out["system_before_user"] and not folded
    out["rendered_head"] = text[:300]

    # Render, then tokenize: apply_chat_template(tokenize=True) returns a dict in newer transformers.
    lens = [len(tok(tok.apply_chat_template(r["messages"], tokenize=False, add_generation_prompt=True, **kw),
                    add_special_tokens=False)["input_ids"]) for r in reqs]
    out["prompt_tokens"] = {"mean": round(statistics.mean(lens)), "max": max(lens)}
    out["fits_context"] = max(lens) + max_tokens <= max_len
    return out


def main() -> int:
    models_dir = Path(os.environ["LT_MODELS"])
    results = Path(os.environ["LT_RESULTS"])
    reg = {k: v for k, v in json.loads((ROOT / "configs" / "models.json").read_text()).items() if not k.startswith("_")}
    calib = json.loads((ROOT / "configs" / "calib.json").read_text())
    common = calib["common_serve_args"]
    max_len = int(serve_value(common, "--max-model-len"))
    max_tokens = int(calib["sampling"]["max_tokens"])
    reqs = [json.loads(line) for line in (ROOT / "data" / "requests.jsonl").read_text(encoding="utf-8").split("\n") if line.strip()]

    rows = [check(k, m, models_dir, reqs, max_len, max_tokens) for k, m in reg.items() if not m.get("download_only")]
    results.mkdir(parents=True, exist_ok=True)
    (results / "model_check.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False))
    for r in rows:
        print(f"{r['model']:14} present={r['present']} gb={r.get('weight_gb', '-')} "
              f"sys_turn={r.get('system_separate_turn', '-')} prompt={r.get('prompt_tokens', '-')} "
              f"fits={r.get('fits_context', '-')} gen={r.get('generation_config', '-')} "
              f"{r.get('template', '')}{r.get('error', '')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
