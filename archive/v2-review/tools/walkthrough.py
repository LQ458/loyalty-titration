#!/usr/bin/env python3
"""Code walkthrough presentation: how each file of the pipeline is written and used, with real excerpts.

  uv run -q --with pygments python3 tools/walkthrough.py   # -> results/titration/v2/review_report/walkthrough.html

Explanations live in design/walkthrough/explanations.json (one object per file: purpose, run, inputs, outputs, flow,
sections with exact line ranges, syntax notes, how to read the output, pitfalls). Code excerpts are read from the files at
build time, so they are always the current code; a range that no longer fits the file is reported and skipped.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import BashLexer, get_lexer_for_filename
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parents[1]
EXPL = json.loads((ROOT / "design/walkthrough/explanations.json").read_text())
OUT = ROOT / "results/titration/v2/review_report/walkthrough.html"

GROUPS = [  # (title, one-line role, files)
    ("1. Stimuli", "what the model is asked", ["tools/titration_domains.py", "tools/titration_build.py"]),
    ("2. Running on the cluster", "how jobs reach a GPU", ["cluster/env.sh", "cluster/prep_image.sbatch", "cluster/prep_models.sbatch",
                                                           "cluster/prep_check.sbatch", "cluster/calib.sbatch", "cluster/analyze.sbatch",
                                                           "cluster/submit_all.sh", "cluster/titration.sbatch",
                                                           "configs/models.json", "configs/titration_v2.json"]),
    ("3. Generating answers", "serving the model and collecting replies", ["tools/run_jobs.py", "tools/calib.py"]),
    ("4. Checking and analysing", "from replies to numbers", ["tools/pilot_check.py", "tools/titration_analyze.py"]),
    ("5. Figures and reports", "from numbers to pages", ["tools/paper_figures.py", "tools/review_report.py", "tools/handbook.py",
                                                         "tools/review_examples.py"]),
    ("6. Review packet", "what the models actually saw and said", ["review/prompts.md", "review/outputs.md"]),
]

FLOW = [  # pipeline map: (label, files, kind)
    ("titration_domains.py", "40 categories, real brands", "py"), ("titration_build.py", "jobs.jsonl (30,160 per model)", "py"),
    ("env.sh + *.sbatch", "image, weights, GPU job", "sh"), ("run_jobs.py (+ calib.Server)", "gens.jsonl per model", "py"),
    ("pilot_check.py", "gate: &ge; 95% parsed", "py"), ("titration_analyze.py", "summary.json, report.md", "py"),
    ("paper_figures.py / review_report.py / handbook.py", "PNG, LaTeX, HTML", "py")]


def esc(s) -> str:
    """Escape prose and turn `inline code` into <code> spans."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(str(s)))


def plain(s) -> str:
    """Escape text shown inside <pre> or <code>: backticks dropped."""
    return html.escape(str(s).replace("`", ""))


def code(path: str, lines: str) -> tuple[str, str | None]:
    text = (ROOT / path).read_text(encoding="utf-8").split("\n")
    a, b = (int(x) for x in lines.split("-"))
    if a < 1 or b > len(text) or a > b:
        return "", f"{path}:{lines} is outside the file ({len(text)} lines)"
    snippet = "\n".join(text[a - 1:b])
    try:
        lexer = get_lexer_for_filename(path)
    except ClassNotFound:  # .sbatch has no registered lexer
        lexer = BashLexer()
    fmt = HtmlFormatter(linenos="inline", linenostart=a, nowrap=False, cssclass="hl")
    return highlight(snippet, lexer, fmt), None


def as_list(v) -> list:
    return v if isinstance(v, list) else ([v] if v else [])


def main() -> int:
    by_file = {d["file"]: d for d in EXPL}
    problems: list[str] = []
    parts: list[str] = []

    flow = "".join(f'<div class="fbox {k}"><b>{esc(f)}</b><br><small>{o}</small></div>' + ('<div class="arrow">&rarr;</div>' if i < len(FLOW) - 1 else "")
                   for i, (f, o, k) in enumerate(FLOW))
    parts.append(f"""<section id="map"><h2>How the files fit together</h2>
<div class="flow">{flow}</div>
<p>Read left to right: stimuli are generated on the laptop, sent to the cluster, answered by each model on one GPU,
gated, analysed with a frozen analysis, and turned into figures and pages. Each section below takes one stage and walks
through its files with the real code.</p>
<h3>How to read each file slide</h3>
<div class="legend">
<div class="lg"><b>Purpose / Run / In / Out</b> &mdash; what the file is for, the exact command, what it reads and writes</div>
<div class="lg"><b>Flow</b> &mdash; the file's steps in order</div>
<div class="lg"><b>Code</b> &mdash; a real excerpt; the numbers are the file's line numbers</div>
<div class="lg"><b>Walkthrough</b> &mdash; the excerpt line by line in plain words</div>
<div class="lg"><b>Syntax</b> &mdash; each Python/Bash construct used there and what it does here</div>
<div class="lg"><b>Reading the output</b> &mdash; how to interpret what this part produces</div>
<div class="lg"><b>Watch out</b> &mdash; things that break or design decisions to keep</div>
</div></section>""")

    syntax_index: dict[str, set[str]] = {}
    gloss: dict[str, str] = {}
    toc = ['<a href="#map">Map</a>']
    for gi, (gtitle, grole, files) in enumerate(GROUPS):
        gid = f"g{gi}"
        toc.append(f'<a href="#{gid}">{esc(gtitle.split(". ", 1)[1])}</a>')
        parts.append(f'<section id="{gid}" class="group"><h2>{esc(gtitle)} <span class="role">&mdash; {esc(grole)}</span></h2>')
        for f in files:
            d = by_file.get(f)
            if not d:
                problems.append(f"no explanation for {f}")
                continue
            fid = f.replace("/", "-").replace(".", "-")
            nlines = len((ROOT / f).read_text(encoding="utf-8").split("\n"))
            steps = "".join(f'<div class="step"><span class="sn">{i + 1}</span>{esc(s)}</div>' for i, s in enumerate(as_list(d.get("flow"))))
            run = "".join(f"<pre class='cmd'>{plain(r)}</pre>" for r in as_list(d.get("run")))
            ins = "".join(f"<li>{esc(x)}</li>" for x in as_list(d.get("inputs"))) or "<li>none</li>"
            outs = "".join(f"<li>{esc(x)}</li>" for x in as_list(d.get("outputs"))) or "<li>none</li>"
            parts.append(f"""<div class="file" id="{fid}"><h3 class="fname"><code>{esc(f)}</code> <small>{nlines} lines</small></h3>
<p class="purpose">{esc(d.get('purpose', ''))}</p>
<div class="two"><div><h4>Run</h4>{run}</div><div><h4>Reads</h4><ul>{ins}</ul><h4>Writes</h4><ul>{outs}</ul></div></div>
<h4>Flow</h4><div class="steps">{steps}</div>""")
            for s in d.get("sections", []):
                block, err = code(f, s["lines"])
                if err:
                    problems.append(err)
                    continue
                how = "".join(f"<li>{esc(h)}</li>" for h in as_list(s.get("how")))
                syn = "".join(f"<tr><td><code>{plain(x.get('construct', ''))}</code></td><td>{esc(x.get('meaning', ''))}</td></tr>"
                              for x in as_list(s.get("syntax")))
                for x in as_list(s.get("syntax")):
                    syntax_index.setdefault(x.get("construct", ""), set()).add(x.get("meaning", ""))
                pit = "".join(f"<li>{esc(p)}</li>" for p in as_list(s.get("pitfalls")))
                interp = s.get("interpret") or ""
                parts.append(f"""<div class="sec"><div class="sechead"><span class="title">{esc(s.get('title', ''))}</span>
<span class="lines">lines {esc(s['lines'])}</span></div>
<p class="what">{esc(s.get('what', ''))}</p>
<div class="codewrap">{block}</div>
<div class="two"><div><h5>Walkthrough</h5><ul>{how}</ul></div>
<div><h5>Syntax</h5><table class="syn">{syn}</table></div></div>
{f'<div class="interp"><b>Reading the output.</b> {esc(interp)}</div>' if interp else ''}
{f'<div class="pit"><b>Watch out.</b><ul>{pit}</ul></div>' if pit else ''}</div>""")
            for g in as_list(d.get("glossary")):
                if isinstance(g, dict):
                    gloss.setdefault(g.get("term", ""), g.get("meaning", ""))
                elif isinstance(g, str) and ":" in g:
                    k, v = g.split(":", 1)
                    gloss.setdefault(k.strip(), v.strip())
            parts.append("</div>")
        parts.append("</section>")

    rows = "".join(f"<tr><td><code>{plain(k)}</code></td><td>{esc(min(v, key=len))}</td></tr>"
                   for k, v in sorted(syntax_index.items(), key=lambda kv: kv[0].lower()) if k)
    parts.append(f'<section id="syntax"><h2>Syntax index</h2><p>Every construct explained above, alphabetical (shortest explanation shown).</p><table class="syn big">{rows}</table></section>')
    toc.append('<a href="#syntax">Syntax index</a>')
    if gloss:
        grows = "".join(f"<tr><td><b>{esc(k)}</b></td><td>{esc(v)}</td></tr>" for k, v in sorted(gloss.items(), key=lambda kv: kv[0].lower()) if k)
        parts.append(f'<section id="gloss"><h2>Glossary</h2><table class="syn big">{grows}</table></section>')
        toc.append('<a href="#gloss">Glossary</a>')

    pyg = HtmlFormatter(cssclass="hl", style="friendly").get_style_defs(".hl")
    css = """
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 20px; line-height: 1.55; color: #1a1a1a;
       max-width: 1280px; margin: 0 auto; padding: 0 36px 80px; }
nav { position: sticky; top: 0; background: #fff; border-bottom: 2px solid #e3e3e3; padding: 10px 0; z-index: 5;
      display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 17px; }
nav a { color: #2b6cb0; text-decoration: none; }
h1 { font-size: 38px; margin: 30px 0 4px; } h2 { font-size: 31px; margin: 0 0 14px; } h3 { font-size: 25px; }
h4 { font-size: 19px; margin: 14px 0 6px; color: #444; } h5 { font-size: 18px; margin: 10px 0 4px; color: #444; }
section { border-top: 3px solid #e3e3e3; padding: 30px 0 10px; scroll-margin-top: 60px; }
.role { font-weight: 400; color: #666; font-size: 22px; }
.file { border: 2px solid #d9d9d9; border-radius: 14px; padding: 4px 24px 18px; margin: 22px 0 34px; }
.fname { margin: 14px 0 4px; } .fname small { color: #888; font-weight: 400; font-size: 16px; }
.purpose { font-size: 21px; }
.two { display: flex; gap: 24px; flex-wrap: wrap; } .two > div { flex: 1 1 480px; min-width: 0; }
pre.cmd { background: #f6f8fa; border: 1px solid #e1e4e8; border-radius: 8px; padding: 10px 12px; font-size: 15px; white-space: pre-wrap; overflow-wrap: anywhere; }
.steps { display: flex; flex-direction: column; gap: 4px; }
.step { display: flex; gap: 10px; align-items: baseline; } .sn { flex: 0 0 30px; height: 30px; border-radius: 15px; background: #2b6cb0;
  color: #fff; font-weight: 700; font-size: 16px; display: inline-flex; align-items: center; justify-content: center; }
.sec { border-top: 1px dashed #ccc; margin-top: 18px; padding-top: 12px; }
.sechead { display: flex; justify-content: space-between; align-items: baseline; }
.sechead .title { font-size: 22px; font-weight: 700; } .sechead .lines { color: #888; font-size: 16px; }
.what { margin: 4px 0 8px; }
.codewrap .hl { background: #fbfbfb; border: 1px solid #e1e4e8; border-radius: 8px; padding: 10px 12px; overflow-x: auto; }
.codewrap pre { margin: 0; font-size: 15.5px; line-height: 1.45; }
.hl .linenos { color: #999; padding-right: 12px; user-select: none; }
table.syn { border-collapse: collapse; width: 100%; font-size: 17px; } table.syn td { border-bottom: 1px solid #e5e5e5; padding: 6px 8px; vertical-align: top; }
table.syn td:first-child { width: 38%; } table.syn.big { font-size: 18px; }
.interp { border-left: 6px solid #2b6cb0; background: #eef4fb; padding: 10px 14px; margin: 10px 0; }
.pit { border-left: 6px solid #c05621; background: #fdf3ee; padding: 6px 14px; margin: 10px 0; } .pit ul { margin: 4px 0; }
.flow { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin: 14px 0; }
.fbox { border: 2px solid #2b6cb0; background: #eef4fb; border-radius: 10px; padding: 8px 12px; text-align: center; font-size: 17px; }
.fbox.sh { border-color: #1d6b3b; background: #edf6ed; }
.arrow { font-size: 26px; color: #666; }
.legend { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; } .lg { border: 1px solid #ddd; border-radius: 8px; padding: 8px 12px; font-size: 18px; }
code { font-size: 0.92em; }
"""
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Loyalty Titration &mdash; code walkthrough</title>
<style>{css}{pyg}</style></head><body>
<h1>Loyalty Titration &mdash; code walkthrough</h1>
<div style="color:#555;font-size:17px">How each file is written and used: real excerpts, line by line, with the syntax and tools explained. Generated from the current code.</div>
<nav>{''.join(toc)}</nav>{''.join(parts)}</body></html>"""
    OUT.write_text(page, encoding="utf-8")
    print("wrote", OUT)
    for p in problems:
        print("PROBLEM:", p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
