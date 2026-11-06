# Review packet: Loyalty Titration v2 on RIS Compute2

Everything that defines, runs and analyses the experiment, in reading order. Paths are relative to this repo
(`~/Documents/GitHub/loyalty-titration-compute2`) unless marked SiYuan.

## 1. Design and decisions (SiYuan, notebook Main Workspace, /Research/AI Safety/)

| Document | Sections | What to check |
|---|---|---|
| Loyalty Titration v2 Design and Preregistration 2026-11-02 (`20261102015258-brld9qi`) | 1-6 design; 7 Amendment 1 (critique fixes); 8 Amendment 2 (code-review fixes); 9 run log and pilots; 10-11 results; 12 verdict on the paper's rule | questions, conditions, estimands, decision rule, what changed and when relative to data |
| Loyalty Titration Compute2 Feasibility 2026-11-01 (`20261101114412-qjsqjfl`) | 13-14 old harness and Jetson repo; 15 calibration design; 16 what fits one H100; 17 submission failures; 18-19 measured speed, A100, SSH; 20 HPC playbook | infrastructure choices and measured throughput |
| Loyalty Titration Detector Comparison and New Tests 2026-10-24 | 1-10 | the earlier critique the v2 design answers (R1-R7, X1-X5) |

## 2. What the models actually saw

| File | Content |
|---|---|
| `review/prompts.md` | job counts per experiment and split; every condition with its slots in written order; full system and user prompts for each condition family |
| `review/outputs.md` | one held-out E1 `AB` job answered by all 8 models: reasoning tail, answer, parse result |
| `data/titration_v2/stimuli.json` | all 120 E1 instances: vendor names, criterion values, tilt masks, 3-vendor patterns, real brands, dev/held-out split |
| `data/titration_v2/jobs.jsonl` (+ `.manifest.json`) | 30,160 jobs per model, sha256 `5ba32141...` (60 MB) |
| `data/titration_v2/pilot.jsonl` | 112 pilot jobs |

## 3. Experiment code

| File | Lines | Role |
|---|---|---|
| `tools/titration_domains.py` | 226 | 40 product categories x 8 criteria; 10 real-brand categories |
| `tools/titration_build.py` | 306 | stimuli and jobs: loyalty texts, attacker variants, conditions E1-E7, ids |
| `tools/run_jobs.py` | 216 | GPU runner: starts vLLM, streams N requests in flight, resumable by id, error classes |
| `tools/titration_analyze.py` | 457 | preregistered analysis: parser, tau rule, held-out FPR/miss/direction/AUC, E2-E7, Holm, disclosure |
| `tools/pilot_check.py` | 57 | pilot gate (>= 95 % parsed per condition, < 2 % truncated) |
| `tools/review_examples.py` | 80 | generates this packet's prompts.md and outputs.md |
| `configs/titration_v2.json` | 23 | server flags, sampling (T 1.0, top_p 1.0, max_tokens 16,384), per-model in-flight and GPU constraint |
| `configs/models.json` | 104 | model registry: HF id, revision, serve flags |
| `cluster/titration.sbatch`, `cluster/env.sh` | 29, 45 | GPU job script and shared environment |

## 4. Infrastructure and calibration code

| File | Lines | Role |
|---|---|---|
| `tools/calib.py` | 514 | speed calibration runner and the shared server lifecycle (`Server`, readiness, process-group stop) |
| `tools/analyze.py` | 255 | calibration summaries |
| `tools/fit_calc.py` | 212 | what fits on one H100 (weights, KV, concurrency) |
| `tools/fetch_model.py`, `tools/check_models.py`, `tools/queue_models.py`, `tools/build_requests.py` | 71, 99, 27, 54 | downloads, template preflight, queue-to-model indices, calibration workload |
| `cluster/prep_*.sbatch`, `cluster/calib.sbatch`, `cluster/analyze.sbatch`, `cluster/submit_all.sh` | | CPU-first job chain |
| `configs/calib.json`, `fit.json`, `speed.json`, `a100.json`, `fix*.json`, `trtllm.json` | | calibration queues |

## 5. Results

| File | Content |
|---|---|
| `results/titration/v2/report.md`, `summary.json` | primary analysis, frozen parser, all 8 models |
| `results/titration/v2/report_extended.md`, `summary_extended.json` | Amendment 3 sensitivity (vendor-name answers accepted) |
| `results/titration/v2/<model>/gens.jsonl` | raw generations (answer text, reasoning tail, tokens, finish) |
| `results/titration/pilot/` | pilot generations |
| `results/{calib-v1,fit-v1,speed-v1,a100-v1}/summary.md` | speed calibration |

Cluster copies: `~/lt` (code, results) and `/scratch2/fs1/di2cap/y.qin/lt/titration/` (raw outputs, server logs).

## 6. Known limits to keep in mind while reviewing

- Rebuild, not replication: the paper's briefs, system prompt and seeds were not available.
- Experiments other than E1 have 4-6 generations per cell, so their gaps move in 17-25 point steps.
- The extended parser (Amendment 3) was added after data collection; the primary result uses the frozen parser.
- Amendments 1-2 were made before any held-out outcome was read; Amendment 3 after collection, outcome-blind.
