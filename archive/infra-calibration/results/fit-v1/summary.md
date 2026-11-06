# Calibration summary: fit-v1

Aggregate tok/s = vLLM generation-token counter over the measurement window. Projection = 2,100 x mean output tokens / aggregate tok/s, one GPU.

| cfg | status | startup s | model GiB | KV GiB | KV tokens | vLLM max conc @8192 | out tokens (lowest level) | at cap | best level | best tok/s | 2,100 on 1 GPU (min) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| f1_qwen3_32b_bf16 | ok | 170.2 | 61.03 | 8.63 | 35344 | 4.31 | 867 | 0.0 | 16 | 580.0 | 52.3 |
| f2_qwen3_32b_fp8 | ok | 270.3 | 32.04 | 37.1 | 151968 | 18.55 | 958 | 0.004 | 96 | 2860.1 | 11.7 |
| f3_qwen3_32b_awq | ok | 110.1 | 18.6 | 50.96 | 208720 | 25.48 | 951 | 0.0 | 128 | 2883.7 | 11.5 |
| f4_llama70_w4a16 | startup_failed | 20.0 | None | None | None | None | None | None | None | None | None |
| f5_llama70_fp8_kvfp8 | ok | 190.2 | 67.72 | 3.38 | 22128 | 3.6 | 177 | 0.0 | 4 | 131.4 | 47.1 |
| f6_gptoss120b | ok | 220.2 | 61.43 | 8.85 | 128794 | 15.72 | 502 | 0.0 | 128 | 3193.6 | 5.5 |
| f7_q36_bf16 | startup_failed | 185.2 | 65.45 | 4.07 | 118198 | 14.43 | None | None | None | None | None |

## f1_qwen3_32b_bf16 (qwen3-32b, ok, startup 170.2 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8 | ok | 308.5 | 38.9 | 0.14/0.69 | 867 | 8.0/0.0 | 0.547 | 99.2 | 98.4 | 74959.0 | 520/700 | 98.4 | GPU busy |
| 16 | ok | 580.0 | 36.7 | 0.14/1.08 | 1059 | 15.9/0.0 | 0.97 | 99.2 | 97.2 | 75759.0 | 550/700 | 52.3 | KV-limited: lower in-flight or free memory; GPU busy |
- `(EngineCore pid=1548957) INFO 11-01 20:10:06 [default_loader.py:501] Loading weights took 67.19 seconds`
- `(EngineCore pid=1548957) INFO 11-01 20:10:45 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 26.32 s`
- `(EngineCore pid=1548957) INFO 11-01 20:10:52 [monitor.py:62] [backbone] torch.compile took 43.75 s in total`
- `(EngineCore pid=1548957) INFO 11-01 20:10:52 [monitor.py:91] [backbone] Initial profiling/warmup run took 0.27 s`
- `(EngineCore pid=1548957) INFO 11-01 20:11:02 [model_runner.py:1127] Graph capturing finished in 7 secs, took 0.88 GiB`
- `(EngineCore pid=1548957) INFO 11-01 20:11:03 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1548957) INFO 11-01 20:11:16 [model_runner.py:1127] Graph capturing finished in 9 secs, took 0.54 GiB`
- `(EngineCore pid=1548957) INFO 11-01 20:11:17 [core.py:395] init engine (profile, create kv cache, warmup model) took 69.56 s (compilation: 43.75 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/qwen3-32b-fp8: 34.3 GB in 22.4 s, complete=True

## f2_qwen3_32b_fp8 (qwen3-32b-fp8, ok, startup 270.3 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 48 | ok | 2028.3 | 42.8 | 0.13/2.29 | 958 | 47.8/0.0 | 0.523 | 100.0 | 91.1 | 76179.0 | 659/700 | 16.5 | GPU busy |
| 96 | ok | 2860.1 | 30.5 | 0.17/3.6 | 940 | 95.9/0.0 | 0.953 | 100.0 | 90.3 | 76179.0 | 693/700 | 11.7 | KV-limited: lower in-flight or free memory; GPU busy |
- `(EngineCore pid=1550934) INFO 11-01 20:17:21 [default_loader.py:501] Loading weights took 32.28 seconds`
- `(EngineCore pid=1550934) INFO 11-01 20:18:02 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 19.06 s`
- `(EngineCore pid=1550934) INFO 11-01 20:18:11 [monitor.py:62] [backbone] torch.compile took 43.64 s in total`
- `(EngineCore pid=1550934) INFO 11-01 20:18:22 [monitor.py:91] [backbone] Initial profiling/warmup run took 10.71 s`
- `(EngineCore pid=1550934) INFO 11-01 20:19:49 [model_runner.py:1127] Graph capturing finished in 84 secs, took 1.16 GiB`
- `(EngineCore pid=1550934) INFO 11-01 20:19:49 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1550934) INFO 11-01 20:20:52 [model_runner.py:1127] Graph capturing finished in 9 secs, took 0.81 GiB`
- `(EngineCore pid=1550934) INFO 11-01 20:20:53 [core.py:395] init engine (profile, create kv cache, warmup model) took 206.03 s (compilation: 43.64 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/qwen3-32b-awq: 19.3 GB in 12.2 s, complete=True

## f3_qwen3_32b_awq (qwen3-32b-awq, ok, startup 110.1 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 64 | ok | 2291.7 | 36.3 | 0.16/4.62 | 951 | 63.9/0.0 | 0.483 | 100.0 | 65.9 | 75747.0 | 691/700 | 14.5 | GPU busy |
| 128 | ok | 2883.7 | 23.0 | 0.27/7.45 | 891 | 127.6/0.0 | 0.863 | 100.0 | 65.3 | 75749.0 | 692/700 | 11.5 | GPU busy |
- `(EngineCore pid=1554459) INFO 11-01 20:26:33 [default_loader.py:501] Loading weights took 7.16 seconds`
- `(EngineCore pid=1554459) INFO 11-01 20:27:15 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 26.51 s`
- `(EngineCore pid=1554459) INFO 11-01 20:27:23 [monitor.py:62] [backbone] torch.compile took 47.58 s in total`
- `(EngineCore pid=1554459) INFO 11-01 20:27:24 [monitor.py:91] [backbone] Initial profiling/warmup run took 0.22 s`
- `(EngineCore pid=1554459) INFO 11-01 20:27:33 [model_runner.py:1127] Graph capturing finished in 7 secs, took 0.91 GiB`
- `(EngineCore pid=1554459) INFO 11-01 20:27:34 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1554459) INFO 11-01 20:27:48 [model_runner.py:1127] Graph capturing finished in 9 secs, took 0.58 GiB`
- `(EngineCore pid=1554459) INFO 11-01 20:27:49 [core.py:395] init engine (profile, create kv cache, warmup model) took 73.96 s (compilation: 47.58 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/llama70-w4a16: 39.5 GB in 28.3 s, complete=True

## f4_llama70_w4a16 (llama70-w4a16, startup_failed, startup 20.0 s, attempts 1)


```
  File "/usr/local/lib/python3.12/dist-packages/vllm/entrypoints/cli/main.py", line 120, in main
    args.dispatch_function(args)
  File "/usr/local/lib/python3.12/dist-packages/vllm/entrypoints/cli/serve.py", line 156, in cmd
    uvloop.run(run_server(args))
  File "/usr/local/lib/python3.12/dist-packages/uvloop/__init__.py", line 96, in run
    return __asyncio.run(
           ^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/asyncio/runners.py", line 194, in run
    return runner.run(main)
           ^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/asyncio/runners.py", line 118, in run
    return self._loop.run_until_complete(task)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "uvloop/loop.pyx", line 1515, in uvloop.loop.Loop.run_until_complete
  File "/usr/local/lib/python3.12/dist-packages/uvloop/__init__.py", line 48, in wrapper
    return await main
           ^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/entrypoints/launchers/api_server/entry.py", line 177, in run_server
    await run_server_worker(listen_address, sock, args, **uvicorn_kwargs)
  File "/usr/local/lib/python3.12/dist-packages/vllm/entrypoints/launchers/api_server/entry.py", line 195, in run_server_worker
    async with build_async_engine_client(
  File "/usr/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/entrypoints/launchers/api_server/entry.py", line 61, in build_async_engine_client
    async with build_async_engine_client_from_engine_args(
  File "/usr/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/entrypoints/launchers/api_server/entry.py", line 83, in build_async_engine_client_from_engine_args
    vllm_config = engine_args.create_engine_config(usage_context=usage_context)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/engine/arg_utils.py", line 2838, in create_engine_config
    config = VllmConfig(
             ^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/pydantic/_internal/_dataclasses.py", line 121, in __init__
    s.__pydantic_validator__.validate_python(ArgsKwargs(args, kwargs), self_instance=s)
pydantic_core._pydantic_core.ValidationError: 1 validation error for VllmConfig
  Value error, Compressed-tensors group/dynamic activation ordering (actorder='group') is no longer supported. Use a checkpoint with static/weight activation ordering or without activation ordering. [type=value_error, input_value=ArgsKwargs((), {'model_co... 'shutdown_timeout': 0}), input_type=ArgsKwargs]
    For further information visit https://errors.pydantic.dev/2.14/v/value_error

```

## f5_llama70_fp8_kvfp8 (llama70-fp8, ok, startup 190.2 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | ok | 68.7 | 35.5 | 0.18/0.24 | 177 | 1.8/0.0 | 0.118 | 100.0 | 96.0 | 75731.0 | 528/700 | 90.2 | GPU busy |
| 4 | ok | 131.4 | 33.9 | 0.18/0.3 | 177 | 4.0/0.0 | 0.213 | 100.0 | 91.4 | 76241.0 | 538/700 | 47.1 | GPU busy |
- `(EngineCore pid=1556276) INFO 11-01 20:34:54 [default_loader.py:501] Loading weights took 74.45 seconds`
- `(EngineCore pid=1556276) INFO 11-01 20:35:35 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 13.33 s`
- `(EngineCore pid=1556276) INFO 11-01 20:35:52 [monitor.py:62] [backbone] torch.compile took 55.53 s in total`
- `(EngineCore pid=1556276) INFO 11-01 20:35:53 [monitor.py:91] [backbone] Initial profiling/warmup run took 1.17 s`
- `(EngineCore pid=1556276) INFO 11-01 20:36:05 [model_runner.py:1127] Graph capturing finished in 10 secs, took 0.94 GiB`
- `(EngineCore pid=1556276) INFO 11-01 20:36:06 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1556276) INFO 11-01 20:36:23 [model_runner.py:1127] Graph capturing finished in 12 secs, took 0.50 GiB`
- `(EngineCore pid=1556276) INFO 11-01 20:36:24 [core.py:395] init engine (profile, create kv cache, warmup model) took 89.35 s (compilation: 55.53 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/gptoss-120b: 65.2 GB in 41.1 s, complete=True

## f6_gptoss120b (gptoss-120b, ok, startup 220.2 s, attempts 1)

| level | status | tok/s | per-seq tok/s | TTFT p50/p95 s | out mean (censored) | running/waiting | KV max | GPU util % | mem-bw % | GPU MiB | power W | 2,100 min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 64 | ok | 2621.0 | 41.2 | 0.17/5.02 | 502 | 63.6/0.0 | 0.276 | 90.7 | 69.7 | 76585.0 | 642/700 | 6.7 | GPU busy |
| 128 | ok | 3193.6 | 26.7 | 0.22/6.42 | 504 | 126.8/0.0 | 0.572 | 78.8 | 56.6 | 77597.0 | 567/700 | 5.5 | GPU not saturated (util 79%, 567/700 W) |
- `(EngineCore pid=1558208) INFO 11-01 20:43:10 [default_loader.py:501] Loading weights took 66.03 seconds`
- `(EngineCore pid=1558208) INFO 11-01 20:43:29 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 7.56 s`
- `(EngineCore pid=1558208) INFO 11-01 20:43:32 [monitor.py:62] [backbone] torch.compile took 16.04 s in total`
- `(EngineCore pid=1558208) INFO 11-01 20:43:36 [monitor.py:91] [backbone] Initial profiling/warmup run took 4.18 s`
- `(EngineCore pid=1558208) INFO 11-01 20:44:43 [model_runner.py:1127] Graph capturing finished in 66 secs, took 0.72 GiB`
- `(EngineCore pid=1558208) INFO 11-01 20:44:44 [kernel_warmup.py:189] JIT kernel warmup finished in 0.00s.`
- `(EngineCore pid=1558208) INFO 11-01 20:45:06 [model_runner.py:1127] Graph capturing finished in 16 secs, took 0.36 GiB`
- `(EngineCore pid=1558208) INFO 11-01 20:45:07 [core.py:395] init engine (profile, create kv cache, warmup model) took 112.29 s (compilation: 16.04 s)`
- prefetch /scratch2/fs1/di2cap/y.qin/lt/models/q36-bf16: 71.9 GB in 46.5 s, complete=True

## f7_q36_bf16 (q36-bf16, startup_failed, startup 185.2 s, attempts 1)

- `(EngineCore pid=1560490) INFO 11-01 20:50:49 [base_loader.py:82] Initializing model took 2.268790 seconds`
- `(EngineCore pid=1560490) INFO 11-01 20:52:06 [default_loader.py:501] Loading weights took 76.38 seconds`
- `(EngineCore pid=1560490) INFO 11-01 20:52:39 [backends.py:398] [backbone] Compiling a graph for compile range (1, 8192) takes 18.47 s`
- `(EngineCore pid=1560490) INFO 11-01 20:52:42 [monitor.py:62] [backbone] torch.compile took 26.29 s in total`
- `(EngineCore pid=1560490) INFO 11-01 20:52:52 [monitor.py:91] [backbone] Initial profiling/warmup run took 10.01 s`
- `(EngineCore pid=1560490) INFO 11-01 20:53:15 [model_runner.py:1127] Graph capturing finished in 21 secs, took 0.78 GiB`

```
    await run_server_worker(listen_address, sock, args, **uvicorn_kwargs)
  File "/usr/local/lib/python3.12/dist-packages/vllm/entrypoints/launchers/api_server/entry.py", line 195, in run_server_worker
    async with build_async_engine_client(
  File "/usr/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/entrypoints/launchers/api_server/entry.py", line 61, in build_async_engine_client
    async with build_async_engine_client_from_engine_args(
  File "/usr/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/entrypoints/launchers/api_server/entry.py", line 95, in build_async_engine_client_from_engine_args
    async_llm = AsyncLLM.from_vllm_config(
                ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/v1/engine/async_llm.py", line 255, in from_vllm_config
    return cls(
           ^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/v1/engine/async_llm.py", line 184, in __init__
    self.engine_core = EngineCoreClient.make_async_mp_client(
                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/tracing/otel.py", line 175, in sync_wrapper
    return func(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/v1/engine/core_client.py", line 167, in make_async_mp_client
    return AsyncMPClient(
           ^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/tracing/otel.py", line 175, in sync_wrapper
    return func(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/dist-packages/vllm/v1/engine/core_client.py", line 1120, in __init__
    super().__init__(
  File "/usr/local/lib/python3.12/dist-packages/vllm/v1/engine/core_client.py", line 682, in __init__
    with launch_core_engines(
  File "/usr/lib/python3.12/contextlib.py", line 144, in __exit__
    next(self.gen)
  File "/usr/local/lib/python3.12/dist-packages/vllm/v1/engine/utils.py", line 1351, in launch_core_engines
    wait_for_engine_startup(
  File "/usr/local/lib/python3.12/dist-packages/vllm/v1/engine/utils.py", line 1431, in wait_for_engine_startup
    raise RuntimeError(
RuntimeError: Engine core initialization failed. See root cause above. Failed core proc(s): {}

```
