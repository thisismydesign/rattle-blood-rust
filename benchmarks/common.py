"""Shared by the benchmark scripts."""

import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
# Blood refuses to keep its cache inside a Git checkout.
WORK = Path.home() / ".cache/rattle-blood-rust"
LANGUAGES = ["Rust", "Blood", "Rattle"]
RATTLE = Path(os.environ.get("RATTLE_HOME", "")).resolve()
RATTLE_LIBS = ["core", "os", "access", "heap", "global", "alloc", "std"]


def run(command, folder, env=None):
    """Runs a command and stops everything if it fails."""
    result = subprocess.run(list(map(str, command)), cwd=folder, env=env, capture_output=True, text=True)
    if result.returncode:
        sys.exit(f"failed: {' '.join(map(str, command))}\n{result.stdout}{result.stderr}")
    return result.stdout


def timed(command, folder, env=None):
    """Runs a command. Returns its output, seconds, and the memory of its biggest process in MB.

    The memory is only right above 25 MB or so, as it includes what Python used to start the command.
    """
    with open(WORK / "output.txt", "w+") as output:
        start = time.perf_counter()
        process = subprocess.Popen(list(map(str, command)), cwd=folder, env=env, stdout=output, stderr=output)
        _, status, usage = os.wait4(process.pid, 0)
        seconds = time.perf_counter() - start
        process.returncode = os.waitstatus_to_exitcode(status)
        output.seek(0)
        text = output.read()
    if process.returncode:
        sys.exit(f"failed: {' '.join(map(str, command))}\n{text}")
    return text, seconds, usage.ru_maxrss / 1024


def rattle_build(name, program, crates, *flags):
    """The command for a Rattle build without proofs."""
    return [
        RATTLE / "bin/rattle", "build", "--unproved", *flags, "--crate-name", name, "--output", program,
        "--library-crates", ",".join(RATTLE_LIBS), *[f"{lib}={RATTLE}/lib/{lib}.rti" for lib in RATTLE_LIBS], *crates,
    ]


def save(name, rows, **more):
    cpu = next(line.split(":")[1].strip() for line in open("/proc/cpuinfo") if line.startswith("model name"))
    report = {
        "machine": f"{cpu}, {os.cpu_count()} threads, {platform.platform()}",
        "versions": {
            "Rust": run(["cargo", "--version"], HERE).strip(),
            "Blood": run(["blood", "--version"], HERE).strip(),
            # The compiler has no version number, so identify it by its hash.
            "Rattle": "sha256 " + hashlib.sha256((RATTLE / "bin/rattle").read_bytes()).hexdigest(),
        },
        **more,
        "rows": rows,
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"{name}.json").write_text(json.dumps(report, indent=1) + "\n")
