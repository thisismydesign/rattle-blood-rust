"""Times builds and tests of generated code: from scratch, and after a one-line change.

    python3 benchmarks/builds.py medium
    python3 benchmarks/builds.py medium --runs 1     # quick check that everything works
"""

import argparse
import os
import random
import shutil
import subprocess
import sys
import time

import generate
from common import HERE, RATTLE, WORK, rattle_build, run, save, timed


class Command:
    """Starts the compiler again for each build, as you would in a terminal."""

    def __init__(self, command, folder, program=None, outputs=(), env=None):
        self.command, self.folder, self.program, self.env = command, folder, program, env
        # What to delete for a build from scratch.
        self.outputs = outputs

    def build(self):
        _, seconds, memory = timed(self.command, self.folder, self.env)
        return seconds, memory

    def clean(self):
        for path in self.outputs:
            shutil.rmtree(path, ignore_errors=True)

    def stop(self):
        pass


class RattleSession:
    """Keeps the compiler running between edits. It rebuilds on each line of input."""

    outputs = ()

    def __init__(self, command, folder, program):
        self.command, self.folder, self.program, self.process = command, folder, program, None

    def build(self):
        start = time.perf_counter()
        if self.process:
            self.process.stdin.write("\n")
            self.process.stdin.flush()
        else:
            self.process = subprocess.Popen(
                list(map(str, self.command)), cwd=self.folder, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
            )
        answer = self.process.stdout.readline()
        if answer != "ok\n":
            sys.exit(f"rattle --incremental answered {answer!r}")
        return time.perf_counter() - start, None

    def stop(self):
        self.process.stdin.close()
        self.process.wait()


def rust(project):
    def command(task, *arguments, program=None):
        # One output folder for each task, so that none of them speeds up another.
        out = project / f"out/rust-{task}"
        env = {**os.environ, "CARGO_TARGET_DIR": str(out)}
        return Command(["cargo", "--quiet", "--offline", *arguments], project / "rust", program and out / program, [out], env)

    return {
        "check": command("check", "check"),
        "dev build": command("dev", "build", program="debug/app"),
        "release build": command("release", "build", "--release", program="release/app"),
        "test": command("test", "test"),
    }


def blood(project):
    def command(task, *arguments, build=False):
        cache, program = project / f"out/blood-cache-{task}", project / f"out/blood-{task}"
        output = ["app.main", "-o", program] if build else []
        env = {**os.environ, "BLOOD_CACHE_DIR": str(cache)}
        return Command(["blood", *arguments, *output], project / "blood", program if build else None, [cache], env)

    return {
        "check": command("check", "check"),
        "dev build": command("dev", "build", "--dev", build=True),
        "release build": command("release", "build", "--release", build=True),
        "test": command("test", "test"),
    }


def rattle(project):
    folder, crate = project / "rust", "app=src/main.rs,core,std"
    session, dev, release, proved, proved_release = (
        project / f"out/rattle-{name}" for name in ("session", "dev", "release", "proved", "proved-release")
    )

    def proofs(program, *flags):
        cache = project / f"out/{program.name}-cache"
        command = [RATTLE / "bin/rattle-run", "--proved", "--build-only", *flags, "--name", "app", "-o", program, "."]
        return Command(command, folder, program, [cache], {**os.environ, "XDG_CACHE_HOME": str(cache)})

    tasks = {
        "dev build": Command(rattle_build("app", dev, [crate]), folder, dev),
        "dev build, compiler kept running": RattleSession(
            rattle_build("app", session, [crate], "--incremental"), folder, session
        ),
        "release build": Command(rattle_build("app", release, [crate], "-O3"), folder, release),
        "dev build with proofs": proofs(proved),
        "release build with proofs": proofs(proved_release, "--release"),
    }
    if "OPEN_RATTLE" in os.environ:
        tests = project / "out/rattle-test"
        tasks["test"] = Command([HERE / "rattle-test.sh", "src/main.rs", tests], folder, outputs=[tests])
    return tasks


def measure(project, kinds, runs, clean_runs, skip):
    """Returns one row for each timed build."""
    rows, value, previous = [], 0, None
    jobs = [
        (language, task, job)
        for language, setup in (("Rust", rust), ("Blood", blood), ("Rattle", rattle))
        for task, job in setup(project).items()
        if task not in skip
    ]

    def build(language, task, job, kind, number):
        seconds, memory = job.build()
        rows.append(dict(language=language, task=task, kind=kind, run=number, seconds=seconds, memory_mb=memory))

    for number in range(clean_runs):
        random.shuffle(jobs)
        for language, task, job in jobs:
            if isinstance(job, Command):
                job.clean()
                build(language, task, job, "from scratch", number)
        print(f"build {number + 1} of {clean_runs} from scratch", file=sys.stderr)
    for _, _, job in jobs:
        if isinstance(job, RattleSession):
            job.build()

    for kind in kinds:
        for number in range(runs):
            # Every edit is new, so no compiler can reuse an older result.
            value += 1
            generate.edit(project, kind, value)
            random.shuffle(jobs)
            outputs = {}
            for language, task, job in jobs:
                build(language, task, job, kind, number)
                if job.program:
                    outputs[language, task] = run([job.program], project).strip()
            if len(set(outputs.values())) != 1:
                sys.exit(f"the programs disagree after edit {value}: {outputs}")
            if previous in outputs.values():
                sys.exit(f"edit {value} did not change the output: {outputs}")
            previous = next(iter(outputs.values()))
            print(f"{kind} edit {number + 1} of {runs}", file=sys.stderr)
        if kind != kinds[-1]:
            # Undo the edits and rebuild, so the next kind starts from a clean, built program.
            generate.edit(project, kind, 0)
            for _, _, job in jobs:
                job.build()

    for _, _, job in jobs:
        job.stop()
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("size", choices=generate.SIZES)
    parser.add_argument("--runs", type=int, default=7, help="edits of each kind")
    parser.add_argument("--clean-runs", type=int, default=3, help="builds from scratch")
    kinds = [generate.LEAF, generate.SHARED]
    parser.add_argument("--edits", nargs="+", choices=kinds, default=kinds)
    parser.add_argument("--skip", nargs="+", default=[], metavar="TASK", help='such as "release build with proofs"')
    options = parser.parse_args()

    project = WORK / options.size
    shutil.rmtree(project, ignore_errors=True)
    generate.generate(project, generate.SIZES[options.size])
    (project / "out").mkdir()
    lines = {
        name: sum(len(path.read_text().splitlines()) for path in (project / folder).rglob(f"*.{suffix}"))
        for name, folder, suffix in (("Rust and Rattle", "rust", "rs"), ("Blood", "blood", "blood"))
    }
    save(f"builds-{options.size}", measure(project, options.edits, options.runs, options.clean_runs, options.skip), lines=lines)


if __name__ == "__main__":
    main()
