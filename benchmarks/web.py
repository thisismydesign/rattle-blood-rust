"""Load-tests the shop servers in web/, and times how long they take to build.

    python3 benchmarks/web.py

Each server gets one CPU core. wrk sends requests from other cores.
"""

import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from common import HERE, LANGUAGES, RUST_ENV, WORK, database, open_rattle, rattle_build, run, save, timed

CPUS = os.cpu_count()
# On a small computer, wrk gets every core but the server's.
SERVER_CPU, CLIENT_CPUS = ("2", "6-11") if CPUS >= 12 else ("0", f"1-{CPUS - 1}")
SOURCES = {"Rust": "rust/src/main.rs", "Blood": "blood/main.blood", "Rattle": "rattle/src/main.rt"}
REQUESTS = {
    "one": ("/products/7", ["-t6", "-c64"]),
    "list": ("/products", ["-t6", "-c64"]),
    "order": ("/orders", ["-t6", "-c64", "-s", HERE / "web/order.lua"]),
    "stored": ("/stored", ["-t1", "-c1"]),
}


def builders(out):
    """The build command for each language and mode, its folder, environment and output."""
    library = Path(os.environ["RATTLE_HTTP"]).resolve() / "src/lib.rt"
    crates = [
        f"rattle_http={library},core,std", open_rattle("foreign"), open_rattle("crypto", "foreign"), open_rattle("tls", "crypto"),
        open_rattle("x509", "crypto", "tls"), open_rattle("postgres", "crypto", "tls", "x509"),
        "web=src/main.rt,core,std,rattle_http,postgres",
    ]
    found = {}
    for mode in ("dev", "release"):
        target, cache = out / f"rust-{mode}", out / f"blood-cache-{mode}"
        flags = ["--release"] if mode == "release" else []
        found["Rust", mode] = (
            ["cargo", "build", "--locked", "--offline", *flags], out / "web/rust", {**RUST_ENV, "CARGO_TARGET_DIR": str(target)},
            target / ("release" if flags else "debug") / "web", target,
        )
        program = out / f"Blood-{mode}"
        found["Blood", mode] = (
            ["blood", "build", f"--{mode}", "--offline", "web.main", "-o", program], out / "web/blood",
            {**os.environ, "BLOOD_CACHE_DIR": str(cache)}, program, cache,
        )
        program = out / f"Rattle-{mode}"
        found["Rattle", mode] = (
            rattle_build("web", program, crates, *(["-O3"] if flags else [])), out / "web/rattle", None, program, None,
        )
    return found


class Server:
    # Below the ports that Linux gives to outgoing connections.
    port = random.randrange(20000, 32000)

    def __init__(self, program):
        # A new port each time, as the old one stays busy for a while.
        Server.port += 1
        self.url = f"http://127.0.0.1:{Server.port}"
        self.process = subprocess.Popen(
            ["taskset", "-c", SERVER_CPU, program, str(Server.port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )

    def __enter__(self):
        for _ in range(100):
            try:
                self.get("/products/7")
                return self
            except OSError:
                time.sleep(0.02)
        sys.exit(f"{self.process.args} did not start")

    def __exit__(self, *_):
        self.process.kill()
        self.process.wait()

    def get(self, path, data=None):
        request = urllib.request.Request(self.url + path, data, {"Content-Type": "application/json"} if data else {})
        return json.load(urllib.request.urlopen(request))

    def load(self, path, options, seconds):
        wrk = ["taskset", "-c", CLIENT_CPUS, "wrk", *options, self.url + path]
        run([*wrk, "-d1s"], HERE)
        report = run([*wrk, f"-d{seconds}s"], HERE)
        if "Non-2xx" in report or "Socket errors" in report:
            sys.exit(report)
        return float(re.search(r"Requests/sec:\s+([\d.]+)", report)[1])

    def memory(self):
        status = Path(f"/proc/{self.process.pid}/status").read_text()
        return int(re.search(r"VmHWM:\s+(\d+)", status)[1]) / 1024


def set_price(out, cents):
    """Changes one line in each server: the price that all products start from."""
    for language, source in SOURCES.items():
        text = (HERE / "web" / source).read_text()
        if text.count("cents: 100 + id * 37") != 1:
            sys.exit(f"cannot edit {source}")
        (out / "web" / source).write_text(text.replace("cents: 100 + id * 37", f"cents: {cents} + id * 37"))


def measure_builds(out, runs):
    commands, rows, price = builders(out), [], 100
    for kind in ("from scratch", "one line changed"):
        for number in range(runs):
            price += 1
            set_price(out, price)
            for language, mode in random.sample(list(commands), len(commands)):
                command, folder, env, program, cache = commands[language, mode]
                if kind == "from scratch" and cache:
                    shutil.rmtree(cache, ignore_errors=True)
                    if language == "Blood":
                        shutil.copytree(out / "blood-packages", cache, symlinks=True)
                _, seconds, _ = timed(command, folder, env)
                rows.append(dict(language=language, mode=mode, kind=kind, run=number, seconds=seconds))
                with Server(program) as server:
                    if server.get("/products/7")["cents"] != price + 7 * 37:
                        sys.exit(f"{language} did not pick up the edit")
    return rows, {language: commands[language, "release"][3] for language in LANGUAGES}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--build-runs", type=int, default=3)
    parser.add_argument("--seconds", type=int, default=2)
    options = parser.parse_args()
    out = WORK / "web"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    # Blood writes next to its sources, so build copies.
    shutil.copytree(HERE / "web", out / "web")
    # Download packages first, so that the network isn't timed.
    run(["cargo", "fetch", "--locked"], out / "web/rust")
    # Blood keeps them in its cache, so each build from scratch gets a copy of this one.
    run(["blood", "pkg", "fetch"], out / "web/blood", {**os.environ, "BLOOD_CACHE_DIR": str(out / "blood-packages")})

    rows = []
    with database():
        builds, programs = measure_builds(out, options.build_runs)
        order = b'{"customer":"ada","items":[{"product":3,"quantity":2},{"product":50,"quantity":1}]}'
        answers = []
        for language in LANGUAGES:
            with Server(programs[language]) as server:
                answers.append([server.get("/products"), server.get("/stored"), server.get("/orders", order)])
        if answers[0] != answers[1] or answers[0] != answers[2]:
            sys.exit("the servers disagree")
        for number in range(options.runs):
            for language in random.sample(LANGUAGES, len(LANGUAGES)):
                with Server(programs[language]) as server:
                    speeds = {name: server.load(path, flags, options.seconds) for name, (path, flags) in REQUESTS.items()}
                    rows.append(dict(language=language, run=number, **speeds, memory_mb=server.memory()))
    sizes = {}
    for language, program in programs.items():
        run(["strip", "-o", out / "stripped", program], out)
        sizes[language] = (out / "stripped").stat().st_size
    save("web", rows, builds=builds, stripped_bytes=sizes)


if __name__ == "__main__":
    main()
