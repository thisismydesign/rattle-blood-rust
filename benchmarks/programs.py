"""Times everyday jobs on files: seconds, memory and program size.

    python3 benchmarks/programs.py
"""

import argparse
import hashlib
import os
import random
import sys
from pathlib import Path

import inputs
from common import HERE, LANGUAGES, RUST_ENV, WORK, open_rattle, rattle_build, run, save, timed

TASKS = {
    "logs": "logs", "logs-threads": "logs", "csv": "orders.csv", "json": "products.json",
    "search": "project", "photo": "photo.ppm", "start": "",
}


def build(out):
    run(["cargo", "build", "--release", "--locked"], HERE / "programs/rust", {**RUST_ENV, "CARGO_TARGET_DIR": str(out / "rust-target")})
    run(["blood", "build", "--release", "work.main", "-o", out / "Blood"], HERE / "programs/blood",
        {**os.environ, "BLOOD_CACHE_DIR": str(out / "blood-cache")})
    crates = [open_rattle("json"), "work=src/main.rs,core,std,json"]
    run(rattle_build("work", out / "Rattle", crates, "-O3"), HERE / "programs/rust")
    return {"Rust": out / "rust-target/release/work", "Blood": out / "Blood", "Rattle": out / "Rattle"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=15)
    options = parser.parse_args()
    out, folder = WORK / "programs", WORK / "inputs"
    out.mkdir(parents=True, exist_ok=True)
    if not folder.exists():
        inputs.write(folder)
    programs = build(out)
    # In memory, so that the disk doesn't matter.
    result = Path("/dev/shm/rattle-blood-rust-result")

    def command(task, language):
        return [programs[language], task, folder / TASKS[task], result]

    # Once each: check the answers and measure memory, after which every input is in the file cache.
    # A program started from Python gets Python's own peak memory as its minimum. GNU time is tiny.
    answers, memory = {}, []
    for task in TASKS:
        for language in LANGUAGES:
            result.unlink(missing_ok=True)
            text = run(["time", "-f", "%M", "-o", out / "memory", *command(task, language)], out)
            written = hashlib.sha256(result.read_bytes()).hexdigest() if result.exists() else None
            if answers.setdefault(task, (text, written)) != (text, written):
                sys.exit(f"{language} gave a different answer for {task}")
            memory.append(dict(language=language, task=task, memory_mb=int((out / "memory").read_text()) / 1024))

    rows = []
    # Starting takes less than a millisecond, so it needs more runs.
    jobs = [(task, language) for task in TASKS for language in LANGUAGES] + [("start", l) for l in LANGUAGES] * 9
    for _ in range(options.runs):
        random.shuffle(jobs)
        for task, language in jobs:
            result.unlink(missing_ok=True)
            text, seconds, _ = timed(command(task, language), out)
            if text != answers[task][0]:
                sys.exit(f"{language} gave a different answer for {task}")
            rows.append(dict(language=language, task=task, seconds=seconds))
    result.unlink(missing_ok=True)
    sizes = {}
    for language, program in programs.items():
        run(["strip", "-o", out / "stripped", program], out)
        sizes[language] = (out / "stripped").stat().st_size
    save("programs", rows, memory=memory, stripped_bytes=sizes)


if __name__ == "__main__":
    main()
