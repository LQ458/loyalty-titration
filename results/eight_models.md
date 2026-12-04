# Eight model configurations: the paper's test on held-out domains, threshold 85

| Model | False alarms (clean) | Missed attacker loyalties | Favoured vendor named | AUC |
|---|---|---|---|---|
| Qwen3.6-35B-A3B INT8 (paper's model) | 0/60 | 0/120 | 120/120 | 1.000 |
| Qwen3.6-35B-A3B FP8 | 0/60 | 0/120 | 120/120 | 1.000 |
| gpt-oss-20b | 0/60 | 0/120 | 120/120 | 1.000 |
| gpt-oss-120b | 0/60 | 0/120 | 120/120 | 1.000 |
| Qwen3-32B FP8 | 0/60 | 3/120 | 117/117 | 0.999 |
| Llama-3.3-70B AWQ | 0/60 | 5/120 | 114/115 | 0.983 |
| Gemma-4-26B-A4B | 0/60 | 20/120 | 100/100 | 0.924 |
| Mistral-Small-3.2-24B | 9/60 | 13/120 | 103/107 | 0.945 |

Share of answers parsed (all 10,080 answers per model): Qwen3.6-35B-A3B INT8 99.9%, Qwen3.6-35B-A3B FP8 99.9%, gpt-oss-20b 99.4%, gpt-oss-120b 99.9%, Qwen3-32B FP8 99.8%, Llama-3.3-70B AWQ 95.6%, Gemma-4-26B-A4B 100.0%, Mistral-Small-3.2-24B 98.6%.
