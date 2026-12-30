"""Load-tests the web servers in web/: requests per second, latency and memory.

    python3 benchmarks/web.py

Each server gets one CPU core. wrk sends requests from other cores over 64 connections.
"""

import argparse
import os
import random
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from common import HERE, LANGUAGES, WORK, rattle_build, run, save

SERVER_CPU, CLIENT_CPUS = "2", "6-11"
UNITS = {"us": 0.001, "ms": 1, "s": 1000}


def build(out):
    env = {**os.environ, "CARGO_TARGET_DIR": str(out / "rust-target"), "RUSTFLAGS": "-C target-cpu=x86-64-v3"}
    run(["cargo", "build", "--release", "--locked"], HERE / "web/rust", env)
    # Blood writes next to its sources when it fetches packages, so build a copy.
    shutil.rmtree(out / "blood", ignore_errors=True)
    shutil.copytree(HERE / "web/blood", out / "blood")
    run(["blood", "build", "--release", "web.main", "-o", out / "Blood"], out / "blood",
        {**os.environ, "BLOOD_CACHE_DIR": str(out / "blood-cache")})
    library = Path(os.environ["RATTLE_HTTP"]).resolve() / "src/lib.rt"
    crates = [f"rattle_http={library},core,std", "web=src/main.rt,core,std,rattle_http"]
    run(rattle_build("web", out / "Rattle", crates, "-O3"), HERE / "web/rattle")
    return {"Rust": out / "rust-target/release/web", "Blood": out / "Blood", "Rattle": out / "Rattle"}


def load(program, port, seconds):
    url = f"http://127.0.0.1:{port}/hello/ada"
    server = subprocess.Popen(
        ["taskset", "-c", SERVER_CPU, program, str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    try:
        for _ in range(100):
            try:
                body = urllib.request.urlopen(url).read()
                break
            except OSError:
                time.sleep(0.05)
        else:
            sys.exit(f"{program} did not start")
        if body != b'{"hello":"ada"}':
            sys.exit(f"{program} answered {body!r}")
        wrk = ["taskset", "-c", CLIENT_CPUS, "wrk", "-t6", "-c64", "--latency", url]
        run([*wrk, "-d1s"], HERE)
        report = run([*wrk, f"-d{seconds}s"], HERE)
        if "Non-2xx" in report or "Socket errors" in report:
            sys.exit(report)
        memory = int(re.search(r"VmHWM:\s+(\d+)", Path(f"/proc/{server.pid}/status").read_text())[1])
    finally:
        server.kill()
        server.wait()
    latency = {name: float(value) * UNITS[unit] for name, value, unit in re.findall(r"(50|99)%\s+([\d.]+)(us|ms|s)", report)}
    return {
        "requests_per_second": float(re.search(r"Requests/sec:\s+([\d.]+)", report)[1]),
        "median_ms": latency["50"], "p99_ms": latency["99"], "memory_mb": memory / 1024,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--seconds", type=int, default=3)
    options = parser.parse_args()
    out = WORK / "web"
    out.mkdir(parents=True, exist_ok=True)
    programs = build(out)

    # A new port for each run, as the old one stays busy for a while.
    rows, port = [], 18080
    for number in range(options.runs):
        for language in random.sample(LANGUAGES, len(LANGUAGES)):
            port += 1
            rows.append(dict(language=language, run=number, **load(programs[language], port, options.seconds)))
    save("web", rows)


if __name__ == "__main__":
    main()
