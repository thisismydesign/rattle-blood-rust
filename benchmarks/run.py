"""Times how long each language takes after a one-line change.

    python3 benchmarks/run.py small              # 10 timed edits of each kind
    python3 benchmarks/run.py small --runs 1     # quick check that everything works

Needs cargo, and blood and clang on PATH. For Rattle, set RATTLE_HOME to a folder
with bin/rattle and lib/*.rti. A language whose compiler is missing is skipped.
"""

import argparse
import hashlib
import json
import os
import platform
import random
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

import generate

ROOT = Path(__file__).resolve().parent.parent
# Blood refuses to keep its cache inside a Git checkout.
WORK = Path.home() / ".cache/rattle-blood-rust"
RATTLE_LIBS = ["core", "os", "access", "heap", "global", "alloc", "std"]


def run(command, folder, env=None):
    result = subprocess.run(command, cwd=folder, env=env, capture_output=True, text=True)
    if result.returncode:
        sys.exit(f"failed: {' '.join(map(str, command))}\n{result.stdout}{result.stderr}")
    return result.stdout


class Command:
    """Starts the compiler again for each build, as you would in a terminal."""

    def __init__(self, command, folder, program=None, env=None):
        self.command, self.folder, self.program, self.env = command, folder, program, env

    def start(self):
        self.build()

    def build(self):
        run(self.command, self.folder, self.env)

    def stop(self):
        pass


class RattleSession:
    """Keeps the compiler running between edits. It rebuilds on each line of input."""

    def __init__(self, command, folder, program):
        self.command, self.folder, self.program = command + ["--incremental"], folder, program

    def start(self):
        self.process = subprocess.Popen(
            self.command, cwd=self.folder, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
        )
        self.wait()

    def build(self):
        self.process.stdin.write("\n")
        self.process.stdin.flush()
        self.wait()

    def wait(self):
        answer = self.process.stdout.readline()
        if answer != "ok\n":
            sys.exit(f"rattle --incremental answered {answer!r}")

    def stop(self):
        self.process.stdin.close()
        self.process.wait()


def rust(project):
    folder = project / "rust"
    env = {**os.environ, "CARGO_TARGET_DIR": str(project / "out/rust")}
    cargo = ["cargo", "--quiet", "--offline"]
    return {
        "check": Command(cargo + ["check"], folder, env=env),
        "dev build": Command(cargo + ["build"], folder, project / "out/rust/debug/app", env),
        "release build": Command(cargo + ["build", "--release"], folder, project / "out/rust/release/app", env),
        "test": Command(cargo + ["test"], folder, env=env),
    }


def blood(project):
    folder = project / "blood"
    dev, release = project / "out/blood-dev", project / "out/blood-release"

    def command(name, *arguments, program=None):
        # One cache for each task. With a shared one, a check would speed up the build after it.
        env = {**os.environ, "BLOOD_CACHE_DIR": str(project / f"out/blood-cache-{name}")}
        return Command(["blood", *arguments], folder, program, env)

    return {
        "check": command("check", "check"),
        "dev build": command("dev", "build", "--dev", "app.main", "-o", str(dev), program=dev),
        "release build": command("release", "build", "--release", "app.main", "-o", str(release), program=release),
        "test": command("test", "test"),
    }


def rattle(project):
    # Without proofs. Rattle has no separate check, and runs tests only with proofs on.
    home, folder = Path(os.environ["RATTLE_HOME"]).resolve(), project / "rust"

    def command(program):
        return [
            str(home / "bin/rattle"), "build", "--unproved", "--crate-name", "app", "--output", str(program),
            "--library-crates", ",".join(RATTLE_LIBS),
            *[f"{lib}={home}/lib/{lib}.rti" for lib in RATTLE_LIBS],
            "app=src/main.rs,core,std",
        ]

    session, dev, release = (project / f"out/rattle-{name}" for name in ("session", "dev", "release"))
    return {
        "dev build": RattleSession(command(session), folder, session),
        "dev build, compiler restarted": Command(command(dev), folder, dev),
        "release build": Command(command(release) + ["-O3"], folder, release),
    }


def rattle_version():
    # The compiler has no version number, so identify it by its hash.
    program = Path(os.environ["RATTLE_HOME"]) / "bin/rattle"
    return "sha256 " + hashlib.sha256(program.read_bytes()).hexdigest()


def languages():
    found = {}
    if shutil.which("cargo"):
        found["Rust"] = (rust, ["cargo", "--version"])
    if shutil.which("blood") and shutil.which("clang"):
        found["Blood"] = (blood, ["blood", "--version"])
    if "RATTLE_HOME" in os.environ:
        found["Rattle"] = (rattle, None)
    return found


def measure(project, runs):
    """Returns one row for each timed build."""
    rows, value, previous = [], 0, None
    jobs = [
        (language, task, builder)
        for language, (setup, _) in languages().items()
        for task, builder in setup(project).items()
    ]
    for language, task, builder in jobs:
        print(f"first build: {language}, {task}", file=sys.stderr)
        builder.start()

    for kind in (generate.LEAF, generate.SHARED):
        for number in range(runs):
            # Every edit is new, so no compiler can reuse an older result.
            value += 1
            generate.edit(project, kind, value)
            random.shuffle(jobs)
            outputs = {}
            for language, task, builder in jobs:
                start = time.perf_counter()
                builder.build()
                seconds = time.perf_counter() - start
                rows.append(dict(language=language, task=task, edit=kind, run=number, seconds=seconds))
                if builder.program:
                    outputs[language, task] = run([str(builder.program)], project).strip()
            if len(set(outputs.values())) != 1:
                sys.exit(f"the programs disagree after edit {value}: {outputs}")
            if previous in outputs.values():
                sys.exit(f"edit {value} did not change the output: {outputs}")
            previous = next(iter(outputs.values()))
            print(f"{kind} edit {number + 1} of {runs}", file=sys.stderr)
        # Undo the edits and rebuild, so the next kind starts from a clean, built program.
        generate.edit(project, kind, 0)
        for _, _, builder in jobs:
            builder.build()

    for _, _, builder in jobs:
        builder.stop()
    return rows


def table(rows):
    lines = ["| Edit | Task | Language | Median | Fastest | Slowest |", "|---|---|---|---:|---:|---:|"]
    groups = {}
    for row in rows:
        groups.setdefault((row["edit"], row["task"], row["language"]), []).append(row["seconds"])
    for (edit, task, language), times in sorted(groups.items()):
        numbers = " | ".join(f"{t:.3f} s" for t in (statistics.median(times), min(times), max(times)))
        lines.append(f"| {edit} | {task} | {language} | {numbers} |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("size", choices=generate.SIZES)
    parser.add_argument("--runs", type=int, default=10)
    options = parser.parse_args()
    if not languages():
        sys.exit("no compiler found")

    project = WORK / options.size
    shutil.rmtree(project, ignore_errors=True)
    generate.generate(project, generate.SIZES[options.size])
    (project / "out").mkdir()

    rows = measure(project, options.runs)
    report = {
        "size": options.size,
        "modules": generate.SIZES[options.size],
        "machine": f"{platform.platform()}, {os.cpu_count()} threads",
        "versions": {name: run(version, ROOT).strip() if version else rattle_version()
                     for name, (_, version) in languages().items()},
        "rows": rows,
    }
    results = ROOT / "results" / f"{options.size}.json"
    results.parent.mkdir(exist_ok=True)
    results.write_text(json.dumps(report, indent=1) + "\n")
    print(table(rows))


if __name__ == "__main__":
    main()
