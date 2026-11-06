# Archive

Material that is no longer part of the current study but is kept for provenance. Nothing here is maintained; scripts
may need their original paths (listed in `MOVES.txt`, one `old -> new` line per moved file or folder) to run again.

| Folder | What it was | Why archived |
|---|---|---|
| `infra-calibration/` | Compute2 bring-up (2026-11-01/02): serving calibration, single-GPU fit ladder, A100 and TensorRT-LLM trials, speed probes; their configs, job scripts (`calib.sbatch`, `analyze.sbatch`, `prep_check.sbatch`, `submit_all.sh`), tools and request file | Answered once; the chosen serving settings live in `configs/titration_v3.json` |
| `v2-pilot/` | v2 pilot run (8 models, 112 answers each) and its gate check | Superseded by the full v2 run in `results/titration/v2/` |
| `v2-review/` | v2 review package: claim-by-claim review (`review.tex/pdf`), handbook, code walkthrough, first v3 design page, Chinese summary, example prompts and outputs | Replaced by the v3 study plan (`docs/study_plan.html`) and the Stage 1 reports |
| `v3-untested/` | Script to pack several small models on one GPU | Never run on the cluster (its one submission was cancelled before starting) |

Raw generations and job files (`*.jsonl`) are not in git; copies stay on Compute2 scratch and on the original machine.
