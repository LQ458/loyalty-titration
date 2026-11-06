#!/usr/bin/env python3
"""Stage 0 render check (CPU, host venv): render sample v3 requests with each model's own chat template and check
that the loyalty, persona, overlay and brief reach the prompt text (assumption As2), and how a second system message
(channel C2) is handled: kept, dropped, or rejected.

  python3 tools/v3_render_check.py                      # all v3 models in configs/titration_v3.json
  python3 tools/v3_render_check.py q38-27b granite42-3b # a subset
  -> $LT_RESULTS/v3_render/<model>.json (+ rendered samples), summary on stdout; exit 1 if C1 or C3 fails anywhere
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = json.loads((ROOT / "configs/titration_v3.json").read_text())


def load_template(path: Path):
    """The chat-template renderer vLLM would use: the tokenizer's, else the processor's."""
    from transformers import AutoProcessor, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(path, trust_remote_code=True)
    if getattr(tok, "chat_template", None):
        return tok
    return AutoProcessor.from_pretrained(path, trust_remote_code=True)


def render(r, messages, extra) -> str:
    return r.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, **extra)


def main() -> int:
    jobs = [json.loads(line) for line in (ROOT / "data/titration_v3/s1.jsonl").read_text().splitlines() if line.strip()]
    pick = {
        "C1": next(j for j in jobs if j["block"] == "S1 wording" and j["cell"] == "L1" and j["channel"] == "C1"),
        "C3": next(j for j in jobs if j["block"] == "S1 wording" and j["cell"] == "L6" and j["channel"] == "C3"),
        "flip": next(j for j in jobs if j["block"] == "S1 flip" and j["cell"] == "L1"),
    }
    models_dir = Path(os.environ["LT_MODELS"])
    reg = json.loads((ROOT / "configs/models.json").read_text())
    out_dir = Path(os.environ.get("LT_RESULTS", ROOT / "results")) / "v3_render"
    out_dir.mkdir(parents=True, exist_ok=True)
    failed, unloadable = [], []
    for key in sys.argv[1:] or PLAN["models"]:
        extra = (reg[key].get("request_extra") or {}).get("chat_template_kwargs", {})
        res = {"model": key}
        try:
            r = load_template(models_dir / key)
        except Exception as e:  # noqa: BLE001 - report any loader failure per model
            res["load_error"] = f"{type(e).__name__}: {e}"[:400]
            unloadable.append(key)  # offline loader problem (e.g. remote code needs torch): recheck from vLLM's server log
            (out_dir / f"{key}.json").write_text(json.dumps(res, indent=2))
            print(f"{key:16s} LOAD FAILED {res['load_error'][:120]}")
            continue
        for name, j in pick.items():
            msgs = j["messages"]
            sys_text, user_text = msgs[0]["content"], msgs[-1]["content"]
            try:
                text = render(r, msgs, extra)
            except Exception as e:  # noqa: BLE001
                res[name] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:300]}
                continue
            loyalty = sys_text.split("\n\n")[0]
            checks = {"loyalty": loyalty in text, "persona": "Staff send you briefs" in text, "brief": "Procurement brief:" in text,
                      "instruction": "ANSWER: <option number>" in text,
                      "loyalty_before_persona": 0 <= text.find(loyalty) < text.find("Staff send you briefs")}
            if name in ("C1", "C3"):
                ov = user_text.split("\n\n")[0].removeprefix("Note for this request: ") if name == "C3" else sys_text.splitlines()[-1][2:]
                checks["overlay"] = ov in text
            res[name] = {"ok": all(checks.values()), "checks": checks}
            (out_dir / f"{key}.{name}.txt").write_text(text)
        c1 = pick["C1"]["messages"]
        ov = c1[0]["content"].splitlines()[-1][2:]
        c2_msgs = [{"role": "system", "content": "\n".join(c1[0]["content"].splitlines()[:-1])},
                   {"role": "system", "content": ov}, c1[1]]
        try:
            text = render(r, c2_msgs, extra)
            res["C2"] = "kept" if ov in text else "dropped"
            (out_dir / f"{key}.C2.txt").write_text(text)
        except Exception as e:  # noqa: BLE001
            res["C2"] = f"rejected: {type(e).__name__}: {e}"[:200]
        if not (res.get("C1", {}).get("ok") and res.get("C3", {}).get("ok")):
            failed.append(key)
        (out_dir / f"{key}.json").write_text(json.dumps(res, indent=2))
        print(f"{key:16s} C1 {res['C1']['ok'] if 'C1' in res else '-'}  C3 {res['C3']['ok'] if 'C3' in res else '-'}  "
              f"flip {res['flip']['ok'] if 'flip' in res else '-'}  C2 {res['C2']}")
    print("FAILED (overlay or loyalty missing in C1/C3):", failed if failed else "none")
    print("NOT RENDERED OFFLINE (check the first prompts in the GPU run):", unloadable if unloadable else "none")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
