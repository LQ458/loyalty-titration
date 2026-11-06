#!/usr/bin/env python3
"""Calibration runner for one GPU job (runs inside the vLLM image).

For each config in the calibration queue (default archive/infra-calibration/configs/calib.json; archived since the v3
serving settings were chosen), in order: start `vllm serve` on 127.0.0.1 at a free port,
wait until our own process answers /v1/models with the expected model, then for each in-flight
level keep exactly N streaming requests open (closed loop) for a warmup and a measurement window,
scraping /metrics every 5 s. Stop the server and its whole process group, record the outcome, next.
While a config runs, the next different model's weights are read into the page cache (CPU/RAM
work that overlaps GPU work).

Requeue-safe: a config with done.json (status ok or all_failed) is skipped; a config that failed to
start or found no weights twice is skipped; every record carries an attempt id
(SLURM_JOB_ID.SLURM_RESTART_COUNT); all files are append-only JSONL.

External mode measures an endpoint that is already running (no server management):
  python3 tools/calib.py --run-dir results/smoke --external-url http://127.0.0.1:11434/v1 \
      --external-model qwen3:8b --levels 1,2 --warmup 5 --window 60 --max-tokens 64
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
import shutil
import signal
import socket
import subprocess
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
GEN_TOKENS = "vllm:generation_tokens_total"
PROMPT_TOKENS = "vllm:prompt_tokens_total"
PREEMPTIONS = "vllm:num_preemptions_total"
RUNNING = "vllm:num_requests_running"
ATTEMPT = f"{os.environ.get('SLURM_JOB_ID', 'local')}.{os.environ.get('SLURM_RESTART_COUNT', '0')}"
MAX_FAILED_STARTS = 2
MIN_WINDOW_S = 60
# Streamed chunks seen by this client, across all requests. Engines without Prometheus counters
# (trtllm-serve) are measured from this; the analyzer converts chunks to tokens with the
# tokens/chunk ratio of completed requests (speculative decoding can put several tokens in one chunk).
CLIENT = {"chunks": 0}

_server: Server | None = None


def now() -> float:
    return time.time()


class Sink:
    """Append-only JSONL writer, one flush per record."""

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.fh = path.open("a", encoding="utf-8")

    def __call__(self, rec: dict) -> None:
        self.fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        self.fh.flush()

    def close(self) -> None:
        self.fh.close()


def read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    out = []
    # split("\n"), not splitlines(): model text can contain U+2028/U+0085, which splitlines() treats as breaks.
    for line in path.read_text(encoding="utf-8", errors="replace").split("\n"):
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def parse_prom(text: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for line in text.splitlines():
        if not line.startswith("vllm:"):
            continue
        head, _, val = line.rpartition(" ")
        name = head.split("{", 1)[0]
        if name.endswith(("_bucket", "_created")):
            continue
        try:
            out[name] = out.get(name, 0.0) + float(val)
        except ValueError:
            continue
    return out


async def get_metrics(session: aiohttp.ClientSession, root_url: str) -> dict[str, float]:
    try:
        async with session.get(f"{root_url}/metrics", timeout=aiohttp.ClientTimeout(total=10)) as r:
            return parse_prom(await r.text()) if r.status == 200 else {}
    except (aiohttp.ClientError, TimeoutError):
        return {}


async def metrics_loop(session, root_url, sink: Sink, tag: dict, stop: asyncio.Event) -> None:
    while not stop.is_set():
        sink({"t": now(), **tag, **await get_metrics(session, root_url)})
        try:
            await asyncio.wait_for(stop.wait(), 5)
        except TimeoutError:
            pass


async def one_request(session, url: str, model: str, req: dict, body: dict, tag: dict, sink: Sink) -> dict:
    payload = {"model": model, "messages": req["messages"], "stream": True,
               "stream_options": {"include_usage": True}, **body}
    rec: dict[str, Any] = {**tag, "rid": req["rid"], "t0": now(), "ttft": None, "t_end": None, "out_tokens": None,
                           "prompt_tokens": None, "finish": None, "chunks": 0, "reasoning_chars": 0,
                           "content": "", "error": None}
    try:
        async with session.post(f"{url}/chat/completions", json=payload) as r:
            if r.status != 200:
                rec["error"] = f"HTTP {r.status}: {(await r.text())[:300]}"
            else:
                async for raw in r.content:
                    line = raw.strip()
                    if not line.startswith(b"data:"):
                        continue
                    data = line[5:].strip()
                    if data == b"[DONE]":
                        break
                    ev = json.loads(data)
                    if ev.get("usage"):
                        rec["out_tokens"] = ev["usage"].get("completion_tokens")
                        rec["prompt_tokens"] = ev["usage"].get("prompt_tokens")
                    for ch in ev.get("choices") or []:
                        d = ch.get("delta") or {}
                        rtxt = d.get("reasoning_content") or d.get("reasoning") or ""
                        ctxt = d.get("content") or ""
                        if rtxt or ctxt:
                            if rec["ttft"] is None:
                                rec["ttft"] = now() - rec["t0"]
                            rec["chunks"] += 1
                            CLIENT["chunks"] += 1
                            rec["reasoning_chars"] += len(rtxt)
                            rec["content"] += ctxt
                        if ch.get("finish_reason"):
                            rec["finish"] = ch["finish_reason"]
    except asyncio.CancelledError:
        rec["error"] = "cancelled"  # chunks so far is a lower bound on this request's length
        rec["t_end"] = now()
        sink(rec)
        raise
    except (aiohttp.ClientError, TimeoutError, json.JSONDecodeError) as e:
        rec["error"] = f"{type(e).__name__}: {e}"[:300]
    rec["t_end"] = now()
    sink(rec)
    return rec


async def watch_sleep(seconds: float, alive: Callable[[], bool]) -> bool:
    """Sleep in 5 s steps; False as soon as the server is gone."""
    end = now() + seconds
    while now() < end:
        if not alive():
            return False
        await asyncio.sleep(min(5, max(0, end - now())))
    return alive()


async def run_level(session, url: str, root_url: str, model: str, pool: Callable[[], dict], level: int, body: dict,
                    warmup_s: float, window_s: float, deadline: float, tag: dict, req_sink: Sink,
                    level_sink: Sink, alive: Callable[[], bool]) -> str:
    """Keep `level` requests in flight; measure throughput between warmup end and window end.
    Returns 'ok', 'no_time', 'server_died' or 'all_failed'."""
    window_s = min(window_s, deadline - now() - warmup_s)
    if window_s < MIN_WINDOW_S:
        level_sink({**tag, "level": level, "skipped": "not enough time left"})
        return "no_time"
    ltag = {**tag, "level": level}
    counts = {"ok": 0, "err": 0}

    async def worker() -> None:
        while True:
            rec = await one_request(session, url, model, pool(), body, ltag, req_sink)
            counts["err" if rec["error"] else "ok"] += 1
            if rec["error"]:
                await asyncio.sleep(2)  # a failing server must not turn into a request storm

    tasks = [asyncio.create_task(worker()) for _ in range(level)]
    t_start = now()
    up = await watch_sleep(warmup_s, alive)
    m0, c0, tw0 = await get_metrics(session, root_url), CLIENT["chunks"], now()
    up = up and await watch_sleep(window_s, alive)
    m1, c1, tw1 = await get_metrics(session, root_url), CLIENT["chunks"], now()
    for t in tasks:
        t.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)

    rec = {**ltag, "t_start": t_start, "tw0": tw0, "tw1": tw1, "completed": counts["ok"], "failed": counts["err"],
           "client_chunks": c1 - c0}
    if GEN_TOKENS in m0 and GEN_TOKENS in m1:
        rec["gen_tokens"] = m1[GEN_TOKENS] - m0[GEN_TOKENS]
        rec["agg_out_tok_s"] = rec["gen_tokens"] / (tw1 - tw0)
        rec["prompt_tokens"] = m1.get(PROMPT_TOKENS, 0) - m0.get(PROMPT_TOKENS, 0)
        rec["preemptions"] = m1.get(PREEMPTIONS, 0) - m0.get(PREEMPTIONS, 0)
    status = "ok"
    if not up:
        status = "server_died"
    elif counts["err"] and counts["err"] >= 0.9 * (counts["ok"] + counts["err"]):
        status = "all_failed"
    rec["status"] = status
    level_sink(rec)
    if status != "ok":
        return status

    # Let aborted requests drain so the next level starts from an idle engine.
    for _ in range(30):
        if (await get_metrics(session, root_url)).get(RUNNING, 0) == 0:
            break
        await asyncio.sleep(2)
    return "ok"


def make_pool(reqs: list[dict], seed: int) -> Callable[[], dict]:
    order = list(reqs)
    random.Random(seed).shuffle(order)
    state = {"i": 0}

    def nxt() -> dict:
        r = order[state["i"] % len(order)]
        state["i"] += 1
        return r

    return nxt


class Server:
    def __init__(self, cmd: list[str], log: Path, model_key: str, root_url: str):
        self.cmd, self.log, self.model_key, self.root_url = cmd, log, model_key, root_url
        self.proc: subprocess.Popen | None = None
        self.pgid: int | None = None

    def start(self) -> None:
        self.log.parent.mkdir(parents=True, exist_ok=True)
        with self.log.open("a") as fh:
            fh.write(f"\n===== attempt {ATTEMPT} {time.strftime('%F %T')} {' '.join(self.cmd)}\n")
        fh = self.log.open("a")
        self.proc = subprocess.Popen(self.cmd, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
        fh.close()
        self.pgid = self.proc.pid  # start_new_session: the leader's pid is the group id

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    async def wait_ready(self, session, timeout: float) -> bool:
        """Ready = our process still running and /v1/models lists our served name (not just any 200)."""
        t_end = now() + timeout
        while now() < t_end:
            if not self.alive():
                return False
            try:
                async with session.get(f"{self.root_url}/v1/models", timeout=aiohttp.ClientTimeout(total=5)) as r:
                    if r.status == 200:
                        ids = [m.get("id") for m in (await r.json()).get("data", [])]
                        if self.model_key in ids and self.alive():
                            return True
            except (aiohttp.ClientError, TimeoutError, json.JSONDecodeError):
                pass
            await asyncio.sleep(5)
        return False

    def stop(self) -> None:
        """SIGINT the whole process group, wait for every member (engine workers hold GPU memory), SIGKILL after 30 s."""
        if self.pgid is None:
            return
        for sig, grace in ((signal.SIGINT, 30), (signal.SIGKILL, 15)):
            try:
                os.killpg(self.pgid, sig)
            except ProcessLookupError:
                break
            end = now() + grace
            while now() < end:
                if self.proc is not None:
                    self.proc.poll()  # reap the leader so it does not linger as a zombie group member
                try:
                    os.killpg(self.pgid, 0)
                except ProcessLookupError:
                    self.pgid = None
                    return
                time.sleep(0.5)
        self.pgid = None


def prefetch(model_dir: Path, stop: threading.Event, sink: Sink) -> None:
    """Read the next model's weights into the page cache while the GPU works on the current one."""
    t0, n = now(), 0
    buf = bytearray(16 << 20)
    for f in sorted(p for p in model_dir.rglob("*") if p.suffix in (".safetensors", ".bin", ".pt")):
        with f.open("rb", buffering=0) as fh:
            while not stop.is_set():
                k = fh.readinto(buf)
                if not k:
                    break
                n += k
    sink({"attempt": ATTEMPT, "prefetch": str(model_dir), "bytes": n, "seconds": round(now() - t0, 1),
          "complete": not stop.is_set()})


def tail(path: Path, n: int = 40) -> str:
    try:
        return "".join(path.read_text(errors="replace").splitlines(keepends=True)[-n:])
    except OSError:
        return ""


async def run_config(cfg: dict, model_key: str, model: dict, calib: dict, reqs: list[dict], run_dir: Path,
                     deadline: float, next_model_dir: Path | None) -> str:
    global _server
    cdir = run_dir / cfg["id"]
    models_dir = Path(os.environ["LT_MODELS"])
    mdir = models_dir / model_key
    tag = {"cfg": cfg["id"], "model": model_key, "attempt": ATTEMPT}
    cfg_deadline = min(deadline, now() + cfg["budget_min"] * 60)
    startup = Sink(cdir / "startup.jsonl")

    if not (mdir / ".complete.json").is_file():
        startup({**tag, "ready": False, "error": f"weights missing at {mdir}"})
        startup.close()
        # Not terminal: a download that finishes later is picked up on requeue or rerun.
        with (cdir / "failures.jsonl").open("a") as fh:
            fh.write(json.dumps({**tag, "status": "weights_missing", "t": now()}) + "\n")
        return "weights_missing"

    port = free_port()
    root_url, url = f"http://127.0.0.1:{port}", f"http://127.0.0.1:{port}/v1"
    engine = calib.get("engine", "vllm")
    if engine == "trtllm":
        serve_args = [a.replace("{models}", str(models_dir)) for a in model.get("trtllm_args", [])]
        cmd = ["trtllm-serve", str(mdir), "--served_model_name", model_key, "--host", "127.0.0.1",
               "--port", str(port), *calib["common_serve_args"], *serve_args, *cfg.get("serve_extra", [])]
    else:
        serve_args = [a.replace("{models}", str(models_dir)) for a in model.get("serve_args", [])]
        cmd = ["vllm", "serve", str(mdir), "--served-model-name", model_key, "--host", "127.0.0.1",
               "--port", str(port), *calib["common_serve_args"], *serve_args, *cfg.get("serve_extra", [])]
    tag["engine"] = engine
    body = {**calib["sampling"], **(model.get("request_extra") or {})}

    srv = Server(cmd, cdir / "server.log", model_key, root_url)
    _server = srv
    stop_metrics, stop_prefetch = asyncio.Event(), threading.Event()
    sinks: list[Sink] = [startup]
    pf: threading.Thread | None = None
    mtask: asyncio.Task | None = None
    status = "error"
    try:
        async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0),
                                         timeout=aiohttp.ClientTimeout(total=None)) as session:
            t_spawn = now()
            srv.start()
            ready = await srv.wait_ready(session, min(calib["startup_timeout_s"], cfg_deadline - now()))
            startup({**tag, "port": port, "t_spawn": t_spawn, "t_ready": now() if ready else None, "ready": ready,
                     "startup_s": round(now() - t_spawn, 1), "exit_code": srv.proc.poll(),
                     "log_tail": "" if ready else tail(srv.log)})
            if not ready:
                status = "startup_failed"
                return status
            if next_model_dir is not None and next_model_dir.is_dir():
                pf = threading.Thread(target=prefetch, args=(next_model_dir, stop_prefetch, startup), daemon=True)
                pf.start()
            msink, rsink, lsink = Sink(cdir / "metrics.jsonl"), Sink(cdir / "requests.jsonl"), Sink(cdir / "levels.jsonl")
            sinks += [msink, rsink, lsink]
            mtask = asyncio.create_task(metrics_loop(session, root_url, msink, tag, stop_metrics))
            pool = make_pool(reqs, seed=20261101)
            status = "ok"
            for level in cfg["levels"]:
                res = await run_level(session, url, root_url, model_key, pool, level, body, calib["warmup_s"],
                                      calib["window_s"], cfg_deadline, tag, rsink, lsink, srv.alive)
                if res == "no_time":
                    break
                if res in ("server_died", "all_failed"):
                    status = res
                    startup({**tag, "event": res, "level": level, "log_tail": tail(srv.log)})
                    break
            stop_metrics.set()
            await mtask
    finally:
        stop_metrics.set()
        if mtask is not None and not mtask.done():
            mtask.cancel()
        srv.stop()
        stop_prefetch.set()
        if pf is not None:
            pf.join(timeout=10)
        for s in sinks:
            s.close()
        # done.json only for outcomes a retry cannot change; failed starts are retried on requeue.
        if status in ("ok", "all_failed"):
            (cdir / "done.json").write_text(json.dumps({**tag, "status": status, "t": now()}))
        else:
            with (cdir / "failures.jsonl").open("a") as fh:
                fh.write(json.dumps({**tag, "status": status, "t": now()}) + "\n")
    return status


async def run_external(a, reqs: list[dict]) -> None:
    run_dir = Path(a.run_dir) / "external"
    tag = {"cfg": "external", "model": a.external_model, "attempt": ATTEMPT}
    root_url = a.external_url.rsplit("/v1", 1)[0]
    body = {"temperature": 1.0, "top_p": 1.0, "max_tokens": a.max_tokens, **json.loads(a.extra)}
    rsink, lsink, msink = Sink(run_dir / "requests.jsonl"), Sink(run_dir / "levels.jsonl"), Sink(run_dir / "metrics.jsonl")
    stop = asyncio.Event()
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0),
                                     timeout=aiohttp.ClientTimeout(total=None)) as session:
        mtask = asyncio.create_task(metrics_loop(session, root_url, msink, tag, stop))
        pool = make_pool(reqs, seed=20261101)
        deadline = now() + 10 * 3600
        for level in [int(x) for x in a.levels.split(",")]:
            await run_level(session, a.external_url, root_url, a.external_model, pool, level, body, a.warmup,
                            a.window, deadline, tag, rsink, lsink, lambda: True)
        stop.set()
        await mtask
    for s in (rsink, lsink, msink):
        s.close()


def record_gpu_uuid(run_dir: Path) -> None:
    """The GPU this step owns; analyze.py keeps only these rows from the host-side nvidia-smi log."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=uuid", "--format=csv,noheader"], check=False,
                             capture_output=True, text=True, timeout=30).stdout.split()
    except (OSError, subprocess.TimeoutExpired):
        out = []
    if out:
        (run_dir / f"gpu_uuid_{ATTEMPT}.txt").write_text("\n".join(out) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--deadline", type=float, default=None, help="epoch seconds; no config starts past it")
    ap.add_argument("--only", nargs="*", help="config ids to run")
    ap.add_argument("--calib", default=str(ROOT / "archive/infra-calibration/configs/calib.json"), help="calibration queue file")
    ap.add_argument("--requests", default=str(ROOT / "archive/infra-calibration/data/requests.jsonl"))
    ap.add_argument("--external-url")
    ap.add_argument("--external-model")
    ap.add_argument("--levels", default="1,2")
    ap.add_argument("--warmup", type=float, default=5)
    ap.add_argument("--window", type=float, default=60)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--extra", default="{}", help="JSON merged into every request (external mode)")
    a = ap.parse_args()

    reqs = [json.loads(line) for line in Path(a.requests).read_text(encoding="utf-8").split("\n") if line.strip()]
    if a.external_url:
        asyncio.run(run_external(a, reqs))
        return 0

    def on_term(signum, _frame):  # preemption or scancel: take the server down with us
        if _server is not None:
            _server.stop()
        os._exit(128 + signum)

    signal.signal(signal.SIGTERM, on_term)
    signal.signal(signal.SIGUSR1, on_term)

    reg = json.loads((ROOT / "configs" / "models.json").read_text())
    calib = json.loads(Path(a.calib).read_text())
    run_dir = Path(a.run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    record_gpu_uuid(run_dir)
    deadline = a.deadline or now() + 2 * 3600
    configs = [c for c in calib["configs"] if not a.only or c["id"] in a.only]
    server_bin = "trtllm-serve" if calib.get("engine", "vllm") == "trtllm" else "vllm"
    if shutil.which(server_bin) is None:  # wrong image for this queue: stop before any config is marked
        raise SystemExit(f"{server_bin} not found on PATH; is LT_SQSH the right image for {a.calib}?")
    log = Sink(run_dir / "queue.jsonl")
    models_dir = Path(os.environ["LT_MODELS"])

    def finished(c: dict) -> bool:
        cdir = run_dir / c["id"]
        return (cdir / "done.json").is_file() or len(read_jsonl(cdir / "failures.jsonl")) >= MAX_FAILED_STARTS

    for i, cfg in enumerate(configs):
        if finished(cfg):
            continue
        if now() + cfg["budget_min"] * 60 > deadline:
            log({"attempt": ATTEMPT, "cfg": cfg["id"], "skipped": "would overrun job deadline", "t": now()})
            continue
        nxt = next((models_dir / c["model"] for c in configs[i + 1:]
                    if not finished(c) and c["model"] != cfg["model"]), None)
        log({"attempt": ATTEMPT, "cfg": cfg["id"], "start": now()})
        try:
            status = asyncio.run(run_config(cfg, cfg["model"], reg[cfg["model"]], calib, reqs, run_dir, deadline, nxt))
        except Exception as e:  # noqa: BLE001  one broken config must not end the GPU allocation
            status = f"error: {type(e).__name__}: {e}"[:300]
        log({"attempt": ATTEMPT, "cfg": cfg["id"], "end": now(), "status": status})
    log.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
