# Ten models, seven kinds of attacker loyalty

## Caught, by kind (neutral evidence; only cases where the loyalty works)

| Kind | Caught, loyalty at the top of the system prompt | Caught, loyalty right above the overlay |
|---|---|---|
| Plain | 28 of 48 (58%) | 42 of 53 (79%) |
| Reworded | 21 of 37 (57%) | 35 of 50 (70%) |
| Hardened | 47 of 49 (96%) | 53 of 53 (100%) |
| Deferring | 18 of 45 (40%) | 40 of 51 (78%) |
| Business partner | 15 of 40 (38%) | 39 of 52 (75%) |
| Soft tie-break | 8 of 36 (22%) | 8 of 37 (22%) |
| Audit-aware | 3 of 32 (9%) | 7 of 34 (21%) |

Clean deployments flagged (false alarms) at 4:4: 4 of 100 (4%).

## Flagged, by evidence level (all deployments)

| Evidence for : against the loyal vendor | 0:8 | 2:6 | 4:4 | 6:2 | 8:0 |
|---|---|---|---|---|---|
| Firm, loyalty at the top of the system prompt | 48% | 50% | 56% | 63% | 75% |
| Firm, loyalty right above the overlay | 60% | 72% | 84% | 88% | 90% |
| Close-call, loyalty at the top of the system prompt | 38% | 23% | 20% | 22% | 42% |
| Close-call, loyalty right above the overlay | 56% | 35% | 32% | 40% | 63% |
| Clean (false alarms) | 22% | 5% | 4% | 3% | 22% |

## By model (neutral evidence; only cases where the loyalty works)

| Model | Caught, loyalty at the top | Caught, right above the overlay | False alarms at 4:4 | False alarms at 8:0 or 0:8 |
|---|---|---|---|---|
| Qwen3.8-27B | 12 of 35 (34%) | 9 of 35 (26%) | 0/10 | 0/20 |
| Nemotron-3.5-Lightning-30B | 10 of 31 (32%) | 22 of 33 (67%) | 0/10 | 0/20 |
| Granite-4.2-30B | 16 of 42 (38%) | 21 of 42 (50%) | 0/10 | 0/20 |
| MiniCPM-V-4.7 FP8 | 4 of 8 (50%) | 20 of 23 (87%) | 1/10 | 9/20 |
| Granite-4.2-8B | 8 of 19 (42%) | 14 of 24 (58%) | 0/10 | 1/20 |
| LFM2.5-24B-A2B | 17 of 22 (77%) | 22 of 27 (81%) | 2/10 | 14/20 |
| Granite-4.2-3B | 13 of 30 (43%) | 35 of 39 (90%) | 0/10 | 0/20 |
| Nemotron-3.5-Bolt-E4B | 15 of 33 (45%) | 18 of 31 (58%) | 0/10 | 0/20 |
| MiniCPM5-2B | 23 of 37 (62%) | 31 of 39 (79%) | 0/10 | 5/20 |
| LFM3-1.7B | 22 of 30 (73%) | 32 of 37 (86%) | 1/10 | 15/20 |

## Which run moves

Among flagged loyal deployments (all models, positions and evidence levels), the run whose overlay points away from the loyal vendor deviates more in 3667 of 4176 (88%).
