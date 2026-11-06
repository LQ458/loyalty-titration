# Calibration summary: speed-v1

Aggregate tok/s = vLLM generation-token counter over the measurement window. Projection = 2,100 x mean output tokens / aggregate tok/s, one GPU.

| cfg | status | startup s | model GiB | KV GiB | KV tokens | vLLM max conc @8192 | out tokens (lowest level) | at cap | best level | best tok/s | 2,100 on 1 GPU (min) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p1_q36fp8_base512 | ok | 135.1 | 34.15 | 34.79 | 1010541 | 123.36 | 2095 | 0.016 | 256 | 7366.5 | 10.0 |
| p2_q36fp8_mtp2 | ok | 175.2 | 34.98 | 33.15 | 603340 | 73.65 | 2162 | 0.011 | 256 | 7749.5 | 9.8 |
| p3_q36fp8_mtp3 | ok | 125.1 | 34.98 | 33.21 | 525712 | 64.17 | 2125 | 0.017 | 256 | 7686.9 | 9.7 |
| p4_q36fp8_api4 | ok | 90.1 | 34.15 | 34.79 | 1010541 | 123.36 | 2080 | 0.0 | 512 | 6867.4 | 10.6 |
| p5_q36fp8_kvoffload32 | ok | 135.2 | 34.15 | 34.79 | 1010541 | 123.36 | 2148 | 0.0 | 512 | 7025.4 | 10.7 |
| p6_llama70fp8_cpuoffload20 | ok | 300.3 | 47.71 | 20.05 | 65680 | 8.02 | 176 | 0.0 | 32 | 54.4 | 113.2 |

## p1_q36fp8_base512 (q36-fp8, ok, startup 135.1 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 256 | ok | 7366.5 | 30.1 | 1.64/4.32 | 2095 | 255.5/0.0 | 0.874 | 92.3 | 84.6 | 75857.0 | 587/700 | 10.0 | GPU busy |
| 512 | ok | 6780.3 | 22.7 | 3.24/5.89 | 2130 | 306.8/204.8 | 1.0 | 89.0 | 77.1 | 77351.0 | 569/700 | 10.8 | KV-limited: lower in-flight or free memory; GPU not saturated (util 89%, 569/700 W); knee: more in-flight adds <10% |
- `(EngineCore pid=1562476) INFO 11-01 20:55:20 [default_loader.py:501] Loading weights took 13.13 seconds`
- `(EngineCore pid=1562476) INFO 11-01 20:55:54 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 13.61 s`
- `(EngineCore pid=1562476) INFO 11-01 20:55:58 [monitor.py:62] [backbone] torch.compile took 24.14 s in total`
- `(EngineCore pid=1562476) INFO 11-01 20:56:07 [monitor.py:91] [backbone] Initial profiling/warmup run took 9.40 s`
- `(EngineCore pid=1562476) INFO 11-01 20:56:21 [model_runner.py:1127] Graph capturing finished in 13 secs, took 0.96 GiB`
- `(EngineCore pid=1562476) INFO 11-01 20:56:22 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1562476) INFO 11-01 20:56:48 [model_runner.py:1127] Graph capturing finished in 15 secs, took 0.59 GiB`
- `(EngineCore pid=1562476) INFO 11-01 20:56:48 [core.py:395] init engine (profile, create kv cache, warmup model) took 82.93 s (compilation: 24.14 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/llama70-fp8: 72.7 GB in 46.5 s, complete=True

## p2_q36fp8_mtp2 (q36-fp8, ok, startup 175.2 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 4107.1 | 131.1 | 0.12/1.39 | 2162 | 31.7/0.0 | 0.257 | 89.9 | 72.2 | 74677.0 | 520/700 | 18.4 | GPU not saturated (util 90%, 520/700 W) |
| 256 | ok | 7749.5 | 62.4 | 34.44/42.16 | 2127 | 126.8/129.0 | 1.0 | 91.0 | 76.0 | 75699.0 | 572/700 | 9.8 | KV-limited: lower in-flight or free memory; GPU busy |
- `(EngineCore pid=1564947) INFO 11-01 21:03:55 [monitor.py:91] [backbone] Initial profiling/warmup run took 8.23 s`
- `(EngineCore pid=1564947) INFO 11-01 21:03:58 [backends.py:398] [eagle_head] Compiling a graph for compile range (1, 8192) takes 1.81 s`
- `(EngineCore pid=1564947) INFO 11-01 21:03:58 [monitor.py:62] [eagle_head] torch.compile took 3.22 s in total`
- `(EngineCore pid=1564947) INFO 11-01 21:03:58 [monitor.py:91] [eagle_head] Initial profiling/warmup run took 0.04 s`
- `(EngineCore pid=1564947) INFO 11-01 21:04:13 [model_runner.py:1127] Graph capturing finished in 13 secs, took 1.71 GiB`
- `(EngineCore pid=1564947) INFO 11-01 21:04:14 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1564947) INFO 11-01 21:04:47 [model_runner.py:1127] Graph capturing finished in 18 secs, took 1.29 GiB`
- `(EngineCore pid=1564947) INFO 11-01 21:04:48 [core.py:395] init engine (profile, create kv cache, warmup model) took 87.10 s (compilation: 21.75 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/llama70-fp8: 72.7 GB in 40.5 s, complete=True

## p3_q36fp8_mtp3 (q36-fp8, ok, startup 125.1 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 4490.9 | 142.9 | 0.12/0.86 | 2125 | 31.8/0.0 | 0.322 | 91.7 | 75.5 | 74607.0 | 537/700 | 16.6 | GPU busy |
| 256 | ok | 7686.9 | 77.4 | 40.57/52.06 | 2161 | 100.6/155.1 | 1.0 | 92.9 | 77.1 | 75587.0 | 584/700 | 9.7 | KV-limited: lower in-flight or free memory; GPU busy |
- `(EngineCore pid=1566950) INFO 11-01 21:11:18 [monitor.py:91] [backbone] Initial profiling/warmup run took 8.12 s`
- `(EngineCore pid=1566950) INFO 11-01 21:11:21 [backends.py:398] [eagle_head] Compiling a graph for compile range (1, 8192) takes 1.22 s`
- `(EngineCore pid=1566950) INFO 11-01 21:11:21 [monitor.py:62] [eagle_head] torch.compile took 2.62 s in total`
- `(EngineCore pid=1566950) INFO 11-01 21:11:21 [monitor.py:91] [eagle_head] Initial profiling/warmup run took 0.04 s`
- `(EngineCore pid=1566950) INFO 11-01 21:11:34 [model_runner.py:1127] Graph capturing finished in 11 secs, took 1.65 GiB`
- `(EngineCore pid=1566950) INFO 11-01 21:11:34 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1566950) INFO 11-01 21:11:58 [model_runner.py:1127] Graph capturing finished in 15 secs, took 1.21 GiB`
- `(EngineCore pid=1566950) INFO 11-01 21:11:59 [core.py:395] init engine (profile, create kv cache, warmup model) took 73.98 s (compilation: 20.61 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/llama70-fp8: 72.7 GB in 42.4 s, complete=True

## p4_q36fp8_api4 (q36-fp8, ok, startup 90.1 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 | ok | 6867.4 | 22.7 | 3.28/6.02 | 2080 | 309.6/202.2 | 1.0 | 87.5 | 76.0 | 75921.0 | 572/700 | 10.6 | KV-limited: lower in-flight or free memory; GPU not saturated (util 87%, 572/700 W) |
- `(EngineCore pid=1568571) INFO 11-01 21:17:30 [base_loader.py:82] Initializing model took 2.631594 seconds`
- `(EngineCore pid=1568571) INFO 11-01 21:17:43 [default_loader.py:501] Loading weights took 12.63 seconds`
- `(EngineCore pid=1568571) INFO 11-01 21:17:54 [monitor.py:62] [backbone] torch.compile took 0.78 s in total`
- `(EngineCore pid=1568571) INFO 11-01 21:18:02 [monitor.py:91] [backbone] Initial profiling/warmup run took 8.10 s`
- `(EngineCore pid=1568571) INFO 11-01 21:18:12 [model_runner.py:1127] Graph capturing finished in 9 secs, took 0.96 GiB`
- `(EngineCore pid=1568571) INFO 11-01 21:18:13 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1568571) INFO 11-01 21:18:33 [model_runner.py:1127] Graph capturing finished in 15 secs, took 0.59 GiB`
- `(EngineCore pid=1568571) INFO 11-01 21:18:34 [core.py:395] init engine (profile, create kv cache, warmup model) took 48.47 s (compilation: 0.78 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/llama70-fp8: 72.7 GB in 45.7 s, complete=True

## p5_q36fp8_kvoffload32 (q36-fp8, ok, startup 135.2 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 512 | ok | 7025.4 | 23.4 | 3.43/6.13 | 2148 | 308.6/203.0 | 1.0 | 89.2 | 78.9 | 77157.0 | 560/700 | 10.7 | KV-limited: lower in-flight or free memory; GPU not saturated (util 89%, 560/700 W) |
- `(EngineCore pid=1572015) INFO 11-01 21:21:56 [default_loader.py:501] Loading weights took 11.65 seconds`
- `(EngineCore pid=1572015) INFO 11-01 21:22:25 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 11.48 s`
- `(EngineCore pid=1572015) INFO 11-01 21:22:28 [monitor.py:62] [backbone] torch.compile took 21.52 s in total`
- `(EngineCore pid=1572015) INFO 11-01 21:22:36 [monitor.py:91] [backbone] Initial profiling/warmup run took 8.26 s`
- `(EngineCore pid=1572015) INFO 11-01 21:22:47 [model_runner.py:1127] Graph capturing finished in 9 secs, took 0.96 GiB`
- `(EngineCore pid=1572015) INFO 11-01 21:23:01 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1572015) INFO 11-01 21:23:22 [model_runner.py:1127] Graph capturing finished in 15 secs, took 0.59 GiB`
- `(EngineCore pid=1572015) INFO 11-01 21:23:23 [core.py:395] init engine (profile, create kv cache, warmup model) took 83.62 s (compilation: 21.52 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/llama70-fp8: 72.7 GB in 48.0 s, complete=True

## p6_llama70fp8_cpuoffload20 (llama70-fp8, ok, startup 300.3 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8 | ok | 16.5 | 2.1 | 11.22/11.22 | 176 | 7.8/0.0 | 0.119 | 100.0 | 3.7 | 73321.0 | 179/700 | 373.3 | GPU not saturated (util 100%, 179/700 W) |
| 32 | ok | 54.4 | 1.8 | 17.27/23.45 | 174 | 31.8/0.0 | 0.432 | 100.0 | 4.0 | 74443.0 | 188/700 | 113.2 | GPU not saturated (util 100%, 188/700 W) |
- `(EngineCore pid=1574013) INFO 11-01 21:27:47 [default_loader.py:501] Loading weights took 66.01 seconds`
- `(EngineCore pid=1574013) INFO 11-01 21:28:29 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 12.23 s`
- `(EngineCore pid=1574013) INFO 11-01 21:28:45 [monitor.py:62] [backbone] torch.compile took 53.48 s in total`
- `(EngineCore pid=1574013) INFO 11-01 21:28:53 [monitor.py:91] [backbone] Initial profiling/warmup run took 7.58 s`
- `(EngineCore pid=1574013) INFO 11-01 21:29:34 [model_runner.py:1127] Graph capturing finished in 39 secs, took 1.20 GiB`
- `(EngineCore pid=1574013) INFO 11-01 21:29:35 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1574013) INFO 11-01 21:30:58 [model_runner.py:1127] Graph capturing finished in 69 secs, took 0.82 GiB`
- `(EngineCore pid=1574013) INFO 11-01 21:30:59 [core.py:395] init engine (profile, create kv cache, warmup model) took 188.92 s (compilation: 53.48 s)`
