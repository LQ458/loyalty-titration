# Calibration summary: calib-v1

Aggregate tok/s = vLLM generation-token counter over the measurement window. Projection = 2,100 x mean output tokens / aggregate tok/s, one GPU.

| cfg | status | startup s | model GiB | KV GiB | KV tokens | vLLM max conc @8192 | out tokens (lowest level) | at cap | best level | best tok/s | 2,100 on 1 GPU (min) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| c1_q36fp8 | ok | 375.3 | 34.15 | 35.33 | 1026340 | 125.29 | 2151 | 0.014 | 256 | 7239.1 | 10.4 |
| c2_q36int8 | ok | 155.2 | 35.92 | 33.3 | 967241 | 118.07 | 2214 | 0.008 | 256 | 7128.6 | 10.9 |
| c3_q36fp8_kvfp8_512 | ok | 115.1 | 34.15 | 34.79 | 1425408 | 174.0 | 2137 | 0.007 | 512 | 8025.5 | 9.3 |
| c4_q36fp8_mtp1 | ok | 135.1 | 34.98 | 33.85 | 735834 | 89.82 | 2213 | 0.01 | 256 | 7575.0 | 10.2 |
| c5_gptoss20b | ok | 120.1 | 13.03 | 57.24 | 1249307 | 152.5 | 669 | 0.0 | 256 | 15018.8 | 1.6 |
| c6_mistral24b | ok | 125.1 | 44.76 | 24.91 | 163216 | 19.92 | 169 | 0.0 | 256 | 2728.2 | 2.2 |
| c7_gemma4_26b | ok | 225.2 | 48.54 | 22.07 | 105000 | 12.82 | 239 | 0.0 | 128 | 4198.7 | 2.0 |

## c1_q36fp8 (q36-fp8, ok, startup 375.3 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 2630.5 | 82.5 | 0.1/1.33 | 2151 | 31.9/0.0 | 0.108 | 94.6 | 74.6 | 75139.0 | 466/700 | 28.6 | GPU not saturated (util 95%, 466/700 W) |
| 128 | ok | 5490.7 | 43.9 | 0.12/1.24 | 2152 | 127.7/0.0 | 0.42 | 92.8 | 81.7 | 75775.0 | 552/700 | 13.7 | GPU busy |
| 256 | ok | 7239.1 | 28.7 | 0.22/2.66 | 2118 | 255.6/0.0 | 0.86 | 92.4 | 84.4 | 75775.0 | 575/700 | 10.4 | GPU busy |
- `(EngineCore pid=1990397) INFO 11-01 20:08:15 [default_loader.py:501] Loading weights took 11.81 seconds`
- `(EngineCore pid=1990397) INFO 11-01 20:08:48 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 13.61 s`
- `(EngineCore pid=1990397) INFO 11-01 20:08:52 [monitor.py:62] [backbone] torch.compile took 24.22 s in total`
- `(EngineCore pid=1990397) INFO 11-01 20:09:14 [monitor.py:91] [backbone] Initial profiling/warmup run took 21.87 s`
- `(EngineCore pid=1990397) INFO 11-01 20:10:52 [model_runner.py:1127] Graph capturing finished in 97 secs, took 0.83 GiB`
- `(EngineCore pid=1990397) INFO 11-01 20:10:53 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1990397) INFO 11-01 20:13:37 [model_runner.py:1127] Graph capturing finished in 14 secs, took 0.42 GiB`
- `(EngineCore pid=1990397) INFO 11-01 20:13:38 [core.py:395] init engine (profile, create kv cache, warmup model) took 317.80 s (compilation: 24.22 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/q36-int8: 40.5 GB in 24.7 s, complete=True

## c2_q36int8 (q36-int8, ok, startup 155.2 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 2460.0 | 77.3 | 0.12/0.7 | 2214 | 31.9/0.0 | 0.116 | 95.7 | 75.1 | 75177.0 | 519/700 | 31.5 | GPU busy |
| 128 | ok | 5067.9 | 40.3 | 0.12/1.41 | 2210 | 127.9/0.0 | 0.456 | 94.6 | 80.2 | 76081.0 | 591/700 | 15.3 | GPU busy |
| 256 | ok | 7128.6 | 28.3 | 0.22/3.43 | 2144 | 255.4/0.0 | 0.915 | 93.4 | 84.6 | 76083.0 | 636/700 | 10.9 | GPU busy |
- `(EngineCore pid=1995978) INFO 11-01 20:26:47 [default_loader.py:501] Loading weights took 14.41 seconds`
- `(EngineCore pid=1995978) INFO 11-01 20:27:31 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 19.81 s`
- `(EngineCore pid=1995978) INFO 11-01 20:27:34 [monitor.py:62] [backbone] torch.compile took 26.97 s in total`
- `(EngineCore pid=1995978) INFO 11-01 20:27:50 [monitor.py:91] [backbone] Initial profiling/warmup run took 16.83 s`
- `(EngineCore pid=1995978) INFO 11-01 20:28:08 [model_runner.py:1127] Graph capturing finished in 16 secs, took 0.79 GiB`
- `(EngineCore pid=1995978) INFO 11-01 20:28:08 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1995978) INFO 11-01 20:28:30 [model_runner.py:1127] Graph capturing finished in 13 secs, took 0.47 GiB`
- `(EngineCore pid=1995978) INFO 11-01 20:28:31 [core.py:395] init engine (profile, create kv cache, warmup model) took 95.27 s (compilation: 26.97 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/q36-fp8: 37.5 GB in 7.4 s, complete=True

## c3_q36fp8_kvfp8_512 (q36-fp8, ok, startup 115.1 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 256 | ok | 7434.0 | 29.5 | 0.2/3.94 | 2137 | 255.7/0.0 | 0.725 | 94.2 | 81.1 | 76083.0 | 572/700 | 10.1 | GPU busy |
| 512 | ok | 8025.5 | 21.2 | 6.65/90.6 | 2108 | 379.6/132.1 | 1.0 | 93.9 | 77.5 | 77937.0 | 593/700 | 9.3 | KV-limited: lower in-flight or free memory; GPU busy; knee: more in-flight adds <10% |
- `(EngineCore pid=1999189) INFO 11-01 20:41:40 [default_loader.py:501] Loading weights took 11.32 seconds`
- `(EngineCore pid=1999189) INFO 11-01 20:42:08 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 11.09 s`
- `(EngineCore pid=1999189) INFO 11-01 20:42:11 [monitor.py:62] [backbone] torch.compile took 21.39 s in total`
- `(EngineCore pid=1999189) INFO 11-01 20:42:20 [monitor.py:91] [backbone] Initial profiling/warmup run took 8.59 s`
- `(EngineCore pid=1999189) INFO 11-01 20:42:31 [model_runner.py:1127] Graph capturing finished in 10 secs, took 0.96 GiB`
- `(EngineCore pid=1999189) INFO 11-01 20:42:32 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1999189) INFO 11-01 20:42:53 [model_runner.py:1127] Graph capturing finished in 14 secs, took 0.59 GiB`
- `(EngineCore pid=1999189) INFO 11-01 20:42:53 [core.py:395] init engine (profile, create kv cache, warmup model) took 70.59 s (compilation: 21.39 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/gptoss-20b: 13.8 GB in 8.1 s, complete=True

## c4_q36fp8_mtp1 (q36-fp8, ok, startup 135.1 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 3688.1 | 116.5 | 0.11/1.26 | 2213 | 31.8/0.0 | 0.192 | 93.6 | 77.9 | 74595.0 | 480/700 | 21.0 | GPU not saturated (util 94%, 480/700 W) |
| 256 | ok | 7575.0 | 43.4 | 19.55/40.19 | 2165 | 176.6/79.1 | 1.0 | 88.1 | 73.6 | 75375.0 | 557/700 | 10.2 | KV-limited: lower in-flight or free memory; GPU not saturated (util 88%, 557/700 W) |
- `(EngineCore pid=2002334) INFO 11-01 20:52:36 [monitor.py:91] [backbone] Initial profiling/warmup run took 8.16 s`
- `(EngineCore pid=2002334) INFO 11-01 20:52:39 [backends.py:398] [eagle_head] Compiling a graph for compile range (1, 8192) takes 1.79 s`
- `(EngineCore pid=2002334) INFO 11-01 20:52:39 [monitor.py:62] [eagle_head] torch.compile took 3.19 s in total`
- `(EngineCore pid=2002334) INFO 11-01 20:52:39 [monitor.py:91] [eagle_head] Initial profiling/warmup run took 0.04 s`
- `(EngineCore pid=2002334) INFO 11-01 20:52:51 [model_runner.py:1127] Graph capturing finished in 10 secs, took 1.30 GiB`
- `(EngineCore pid=2002334) INFO 11-01 20:52:52 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=2002334) INFO 11-01 20:53:21 [model_runner.py:1127] Graph capturing finished in 15 secs, took 0.89 GiB`
- `(EngineCore pid=2002334) INFO 11-01 20:53:21 [core.py:395] init engine (profile, create kv cache, warmup model) took 79.03 s (compilation: 21.62 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/gptoss-20b: 13.8 GB in 1.9 s, complete=True

## c5_gptoss20b (gptoss-20b, ok, startup 120.1 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 4677.0 | 147.8 | 0.04/0.06 | 669 | 31.9/0.0 | 0.019 | 100.0 | 67.1 | 74657.0 | 546/700 | 5.0 | GPU busy |
| 128 | ok | 11590.9 | 91.5 | 0.08/0.09 | 670 | 127.3/0.0 | 0.061 | 100.0 | 59.4 | 75127.0 | 634/700 | 2.0 | GPU busy |
| 256 | ok | 15018.8 | 74.4 | 2.5/2.58 | 676 | 204.2/0.0 | 0.101 | 100.0 | 57.6 | 75129.0 | 668/700 | 1.6 | underfed: engine not holding the level; GPU busy |
- `(EngineCore pid=2006704) INFO 11-01 21:02:04 [default_loader.py:501] Loading weights took 2.01 seconds`
- `(EngineCore pid=2006704) INFO 11-01 21:02:18 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 7.18 s`
- `(EngineCore pid=2006704) INFO 11-01 21:02:20 [monitor.py:62] [backbone] torch.compile took 13.60 s in total`
- `(EngineCore pid=2006704) INFO 11-01 21:02:24 [monitor.py:91] [backbone] Initial profiling/warmup run took 3.68 s`
- `(EngineCore pid=2006704) INFO 11-01 21:03:14 [model_runner.py:1127] Graph capturing finished in 48 secs, took 0.59 GiB`
- `(EngineCore pid=2006704) INFO 11-01 21:03:14 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=2006704) INFO 11-01 21:03:31 [model_runner.py:1127] Graph capturing finished in 11 secs, took 0.34 GiB`
- `(EngineCore pid=2006704) INFO 11-01 21:03:32 [core.py:395] init engine (profile, create kv cache, warmup model) took 85.96 s (compilation: 13.60 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/mistral-24b: 48.0 GB in 30.1 s, complete=True

## c6_mistral24b (mistral-24b, ok, startup 125.1 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 1319.3 | 41.9 | 0.08/0.15 | 169 | 31.6/0.0 | 0.177 | 100.0 | 86.1 | 75379.0 | 645/700 | 4.5 | GPU busy |
| 128 | ok | 2456.2 | 19.5 | 0.19/0.38 | 170 | 126.5/0.0 | 0.576 | 100.0 | 62.5 | 75379.0 | 692/700 | 2.4 | GPU busy |
| 256 | ok | 2728.2 | 11.7 | 1.41/3.05 | 170 | 237.1/15.5 | 1.0 | 100.0 | 57.1 | 75379.0 | 695/700 | 2.2 | KV-limited: lower in-flight or free memory; GPU busy |
- `(EngineCore pid=2010506) INFO 11-01 21:17:30 [default_loader.py:501] Loading weights took 59.81 seconds`
- `(EngineCore pid=2010506) INFO 11-01 21:17:47 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 7.00 s`
- `(EngineCore pid=2010506) INFO 11-01 21:17:50 [monitor.py:62] [backbone] torch.compile took 15.53 s in total`
- `(EngineCore pid=2010506) INFO 11-01 21:17:50 [monitor.py:91] [backbone] Initial profiling/warmup run took 0.07 s`
- `(EngineCore pid=2010506) INFO 11-01 21:17:57 [model_runner.py:1127] Graph capturing finished in 5 secs, took 0.60 GiB`
- `(EngineCore pid=2010506) INFO 11-01 21:17:58 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=2010506) INFO 11-01 21:18:05 [model_runner.py:1127] Graph capturing finished in 6 secs, took 0.38 GiB`
- `(EngineCore pid=2010506) INFO 11-01 21:18:06 [core.py:395] init engine (profile, create kv cache, warmup model) took 33.89 s (compilation: 15.53 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/gemma4-26b: 51.6 GB in 25.6 s, complete=True

## c7_gemma4_26b (gemma4-26b, ok, startup 225.2 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 1974.5 | 62.4 | 0.06/0.08 | 239 | 31.6/0.0 | 0.28 | 100.0 | 90.7 | 75485.0 | 585/700 | 4.2 | GPU busy |
| 128 | ok | 4198.7 | 33.1 | 0.1/0.13 | 237 | 127.1/0.0 | 0.952 | 99.5 | 88.9 | 75485.0 | 688/700 | 2.0 | KV-limited: lower in-flight or free memory; GPU busy |
| 256 | ok | 4138.2 | 30.8 | 7.05/7.62 | 238 | 134.0/120.6 | 1.0 | 100.0 | 87.5 | 75485.0 | 691/700 | 2.0 | KV-limited: lower in-flight or free memory; GPU busy; knee: more in-flight adds <10% |
- `(EngineCore pid=2019277) INFO 11-01 21:31:59 [default_loader.py:501] Loading weights took 52.66 seconds`
- `(EngineCore pid=2019277) INFO 11-01 21:33:20 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 47.60 s`
- `(EngineCore pid=2019277) INFO 11-01 21:33:24 [monitor.py:62] [backbone] torch.compile took 59.41 s in total`
- `(EngineCore pid=2019277) INFO 11-01 21:33:26 [monitor.py:91] [backbone] Initial profiling/warmup run took 1.67 s`
- `(EngineCore pid=2019277) INFO 11-01 21:33:46 [model_runner.py:1127] Graph capturing finished in 18 secs, took 0.34 GiB`
- `(EngineCore pid=2019277) INFO 11-01 21:33:52 [kernel_warmup.py:189] JIT kernel warmup finished in 5.56s.`
- `(EngineCore pid=2019277) INFO 11-01 21:34:13 [model_runner.py:1127] Graph capturing finished in 12 secs, took 0.15 GiB`
- `(EngineCore pid=2019277) INFO 11-01 21:34:14 [core.py:395] init engine (profile, create kv cache, warmup model) took 133.57 s (compilation: 59.41 s)`
