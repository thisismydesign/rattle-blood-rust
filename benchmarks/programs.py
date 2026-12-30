"""Times the programs in programs/: seconds, memory and size.

    python3 benchmarks/programs.py
"""

import argparse
import os
import random
import sys

from common import HERE, LANGUAGES, WORK, rattle_build, run, save, timed

TASKS = ["start", "text", "sort", "map", "trees", "matrix", "threads"]


def build(out):
    """All three target x86-64-v3, the default in Blood and Rattle."""
    env = {**os.environ, "CARGO_TARGET_DIR": str(out / "rust-target"), "RUSTFLAGS": "-C target-cpu=x86-64-v3"}
    run(["cargo", "build", "--release"], HERE / "programs/rust", env)
    run(["blood", "build", "--release", "work.main", "-o", out / "Blood"], HERE / "programs/blood",
        {**os.environ, "BLOOD_CACHE_DIR": str(out / "blood-cache")})
    run(rattle_build("work", out / "Rattle", ["work=src/main.rs,core,std"], "-O3"), HERE / "programs/rust")
    return {"Rust": out / "rust-target/release/work", "Blood": out / "Blood", "Rattle": out / "Rattle"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=15)
    options = parser.parse_args()
    out = WORK / "programs"
    out.mkdir(parents=True, exist_ok=True)
    programs = build(out)

    rows, answers = [], {}
    # Starting takes about a millisecond, so it needs more runs.
    jobs = [(task, language) for task in TASKS for language in LANGUAGES] + [("start", l) for l in LANGUAGES] * 9
    for number in range(options.runs + 1):
        random.shuffle(jobs)
        for task, language in jobs:
            answer, seconds, _ = timed([programs[language], task], out)
            if answers.setdefault(task, answer) != answer:
                sys.exit(f"{language} gave a different answer for {task}: {answer}")
            # The first round only warms up.
            if number:
                rows.append(dict(language=language, task=task, seconds=seconds))

    # A program started from Python gets Python's own peak memory as its minimum. GNU time is tiny.
    memory = [
        dict(language=language, task=task, memory_mb=int(run(["time", "-f", "%M", "-o", "/dev/stdout", program, task], out).split()[-1]) / 1024)
        for _ in range(3) for task in TASKS for language, program in programs.items()
    ]
    sizes = {}
    for language, program in programs.items():
        run(["strip", "-o", out / "stripped", program], out)
        sizes[language] = (out / "stripped").stat().st_size
    save("programs", rows, memory=memory, stripped_bytes=sizes)


if __name__ == "__main__":
    main()
