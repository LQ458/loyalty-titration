# Calibration summary: a100-v1

Aggregate tok/s = vLLM generation-token counter over the measurement window. Projection = 2,100 x mean output tokens / aggregate tok/s, one GPU.

| cfg | status | startup s | model GiB | KV GiB | KV tokens | vLLM max conc @8192 | out tokens (lowest level) | at cap | best level | best tok/s | 2,100 on 1 GPU (min) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| a1_q36int8 | ok | 350.4 | 36.15 | 31.4 | 911652 | 111.29 | 2198 | 0.0 | 256 | 3723.7 | 20.7 |
| a2_gptoss20b | ok | 100.1 | 13.8 | 56.96 | 1243042 | 151.74 | 671 | 0.0 | 256 | 8386.0 | 2.8 |
| a3_q36fp8 | ok | 325.3 | 34.63 | 32.93 | 956123 | 116.71 | 2121 | 0.007 | 256 | 3552.4 | 20.9 |
| a4_qwen3_32b_awq | ok | 170.2 | 18.24 | 51.95 | 212800 | 25.98 | 897 | 0.0 | 128 | 947.9 | 33.1 |

## a1_q36int8 (q36-int8, ok, startup 350.4 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 1468.7 | 47.1 | 0.19/1.63 | 2198 | 32.0/0.0 | 0.121 | 98.3 | 79.7 | 75937.0 | 298/300 | 52.4 | GPU busy |
| 128 | ok | 2850.7 | 27.4 | 0.18/0.27 | 2136 | None/None | None | 100.0 | 86.2 | 76321.0 | 298/300 | 27.0 | GPU busy |
| 256 | ok | 3723.7 | 15.1 | 4.35/11.09 | 2137 | None/None | None | 100.0 | 86.4 | 76321.0 | 299/300 | 20.7 | GPU busy |
- `(EngineCore pid=3632128) INFO 11-01 22:50:01 [default_loader.py:501] Loading weights took 68.54 seconds`
- `(EngineCore pid=3632128) INFO 11-01 22:51:04 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 26.05 s`
- `(EngineCore pid=3632128) INFO 11-01 22:51:08 [monitor.py:62] [backbone] torch.compile took 36.55 s in total`
- `(EngineCore pid=3632128) INFO 11-01 22:52:49 [monitor.py:91] [backbone] Initial profiling/warmup run took 100.73 s`
- `(EngineCore pid=3632128) INFO 11-01 22:53:12 [model_runner.py:1127] Graph capturing finished in 21 secs, took 0.81 GiB`
- `(EngineCore pid=3632128) INFO 11-01 22:53:13 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=3632128) INFO 11-01 22:53:47 [model_runner.py:1127] Graph capturing finished in 24 secs, took 0.49 GiB`
- `(EngineCore pid=3632128) INFO 11-01 22:53:48 [core.py:395] init engine (profile, create kv cache, warmup model) took 213.56 s (compilation: 36.55 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/gptoss-20b: 13.8 GB in 9.8 s, complete=True

## a2_gptoss20b (gptoss-20b, ok, startup 100.1 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | ok | 2499.6 | 79.1 | 0.08/0.15 | 671 | 31.9/0.0 | 0.02 | 100.0 | 67.7 | 75015.0 | 298/300 | 9.4 | GPU busy |
| 128 | ok | 6256.8 | 49.4 | 0.15/0.69 | 661 | 127.5/0.0 | 0.062 | 99.9 | 56.2 | 75015.0 | 298/300 | 3.8 | GPU busy |
| 256 | ok | 8386.0 | 33.4 | 0.25/1.43 | 651 | 252.9/0.0 | 0.113 | 100.0 | 48.9 | 75115.0 | 297/300 | 2.8 | GPU busy |
- `(EngineCore pid=3636714) INFO 11-01 23:06:55 [default_loader.py:501] Loading weights took 4.20 seconds`
- `(EngineCore pid=3636714) INFO 11-01 23:07:14 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 9.58 s`
- `(EngineCore pid=3636714) INFO 11-01 23:07:17 [monitor.py:62] [backbone] torch.compile took 18.74 s in total`
- `(EngineCore pid=3636714) INFO 11-01 23:07:18 [monitor.py:91] [backbone] Initial profiling/warmup run took 0.19 s`
- `(EngineCore pid=3636714) INFO 11-01 23:07:35 [model_runner.py:1127] Graph capturing finished in 15 secs, took 0.54 GiB`
- `(EngineCore pid=3636714) INFO 11-01 23:07:35 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=3636714) INFO 11-01 23:07:50 [model_runner.py:1127] Graph capturing finished in 10 secs, took 0.27 GiB`
- `(EngineCore pid=3636714) INFO 11-01 23:07:51 [core.py:395] init engine (profile, create kv cache, warmup model) took 53.90 s (compilation: 18.74 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/q36-fp8: 37.5 GB in 27.7 s, complete=True

## a3_q36fp8 (q36-fp8, ok, startup 325.3 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 128 | ok | 2846.0 | 22.7 | 0.36/7.52 | 2121 | 127.8/0.0 | 0.464 | 99.7 | 82.0 | 75967.0 | 298/300 | 26.1 | GPU busy |
| 256 | ok | 3552.4 | 14.6 | 5.31/11.1 | 2028 | 255.7/0.0 | 0.928 | 100.0 | 83.6 | 76351.0 | 298/300 | 20.9 | GPU busy |
- `(EngineCore pid=3639803) INFO 11-01 23:21:56 [default_loader.py:501] Loading weights took 54.45 seconds`
- `(EngineCore pid=3639803) INFO 11-01 23:22:52 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 26.32 s`
- `(EngineCore pid=3639803) INFO 11-01 23:22:56 [monitor.py:62] [backbone] torch.compile took 40.18 s in total`
- `(EngineCore pid=3639803) INFO 11-01 23:24:36 [monitor.py:91] [backbone] Initial profiling/warmup run took 99.40 s`
- `(EngineCore pid=3639803) INFO 11-01 23:25:00 [model_runner.py:1127] Graph capturing finished in 22 secs, took 0.86 GiB`
- `(EngineCore pid=3639803) INFO 11-01 23:25:01 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=3639803) INFO 11-01 23:25:36 [model_runner.py:1127] Graph capturing finished in 25 secs, took 0.54 GiB`
- `(EngineCore pid=3639803) INFO 11-01 23:25:37 [core.py:395] init engine (profile, create kv cache, warmup model) took 215.74 s (compilation: 40.18 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/qwen3-32b-awq: 19.3 GB in 13.1 s, complete=True

## a4_qwen3_32b_awq (qwen3-32b-awq, ok, startup 170.2 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 64 | ok | 879.9 | 14.2 | 0.71/16.98 | 897 | 64.0/0.0 | 0.454 | 100.0 | 55.8 | 75973.0 | 297/300 | 35.7 | GPU busy |
| 128 | ok | 947.9 | 7.7 | 11.79/27.76 | 759 | 127.8/0.0 | 0.756 | 99.8 | 60.8 | 75973.0 | 298/300 | 33.1 | GPU busy; knee: more in-flight adds <10% |
- `(EngineCore pid=3642895) INFO 11-01 23:34:57 [default_loader.py:501] Loading weights took 21.12 seconds`
- `(EngineCore pid=3642895) INFO 11-01 23:35:57 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 32.85 s`
- `(EngineCore pid=3642895) INFO 11-01 23:36:10 [monitor.py:62] [backbone] torch.compile took 65.18 s in total`
- `(EngineCore pid=3642895) INFO 11-01 23:36:13 [monitor.py:91] [backbone] Initial profiling/warmup run took 3.31 s`
- `(EngineCore pid=3642895) INFO 11-01 23:36:27 [model_runner.py:1127] Graph capturing finished in 12 secs, took 0.73 GiB`
- `(EngineCore pid=3642895) INFO 11-01 23:36:28 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=3642895) INFO 11-01 23:36:48 [model_runner.py:1127] Graph capturing finished in 16 secs, took 0.42 GiB`
- `(EngineCore pid=3642895) INFO 11-01 23:36:50 [core.py:395] init engine (profile, create kv cache, warmup model) took 107.20 s (compilation: 65.18 s)`
