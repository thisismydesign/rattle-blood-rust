"""Writes the measured tables into README.md from the files in results/.

    python3 benchmarks/tables.py
"""

import json
import re
from statistics import median

from common import HERE, LANGUAGES, RESULTS

README = HERE.parent / "README.md"
NONE = "–"


def load(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def middle(rows, field, **wanted):
    values = [row[field] for row in rows if all(row[key] == value for key, value in wanted.items())]
    return median(values) if values else None


def digits(value):
    return f"{value:.3f}" if value < 0.1 else f"{value:.2f}" if value < 10 else f"{value:.0f}"


def seconds(value):
    return f"{value * 1000:.2g} ms" if value < 0.01 else f"{value * 1000:.0f} ms" if value < 1 else f"{digits(value)} s"


def megabytes(value):
    return f"{value:.1f} MB" if value < 10 else f"{value:,.0f} MB"


def row(name, values, show, highest=False):
    """One table row, with the best value and any within 5% of it in bold."""
    known = [value for value in values if value is not None]
    best = max(known) if highest else min(known)
    cells = []
    for value in values:
        close = value is not None and (value >= best * 0.95 if highest else value <= best * 1.05)
        text = NONE if value is None else show(value)
        cells.append(f"**{text}**" if close and len(known) > 1 else text)
    return f"| {name} | {' | '.join(cells)} |"


def head(*columns):
    return [f"| {' | '.join(columns)} |", "|---|" + "---:|" * (len(columns) - 1)]


PROGRAMS = {
    "text": "Count words, 6M words",
    "sort": "Sort 10M integers",
    "map": "Hash map, 5M entries",
    "trees": "Binary trees, 10M nodes",
    "matrix": "Matrix multiply, 1024 × 1024",
    "threads": "Number crunching, 8 threads",
    "start": "Start and exit",
}


def speed():
    web, programs = load("web")["rows"], load("programs")["rows"]
    lines = head("", *LANGUAGES)
    lines.append(row("Web server, requests/s", [middle(web, "requests_per_second", language=l) for l in LANGUAGES],
                     lambda value: f"{value / 1000:,.0f}k", highest=True))
    lines.append(row("Web server, slowest 1%", [middle(web, "p99_ms", language=l) for l in LANGUAGES],
                     lambda value: f"{value:.2f} ms"))
    for task, name in PROGRAMS.items():
        lines.append(row(name, [middle(programs, "seconds", language=l, task=task) for l in LANGUAGES], seconds))
    return lines


def memory():
    web, programs = load("web")["rows"], load("programs")
    lines = head("Peak memory", *LANGUAGES)
    lines.append(row("Web server", [middle(web, "memory_mb", language=l) for l in LANGUAGES], megabytes))
    for task, name in PROGRAMS.items():
        if task != "threads":
            values = [middle(programs["memory"], "memory_mb", language=l, task=task) for l in LANGUAGES]
            lines.append(row(name, values, megabytes))
    sizes = [programs["stripped_bytes"][l] / 1000 for l in LANGUAGES]
    lines.append(row("Program size on disk", sizes, lambda value: f"{value:.0f} KB"))
    return lines


def build_values(rows, field, task, kind):
    return [middle(rows, field, language=l, task=task, kind=kind) for l in LANGUAGES] + [
        middle(rows, field, language="Rattle", task=f"{task} with proofs", kind=kind)
    ]


def builds():
    rows = load("builds-medium")["rows"]
    lines = head("", *LANGUAGES, "Rattle with proofs")
    names = {
        "check": "Check for errors", "dev build": "Dev build", "dev build, compiler kept running": "Dev build, compiler kept running",
        "release build": "Release build", "test": "Build and run tests",
    }
    for kind, prefix in (("from scratch", "From scratch"), ("leaf", "After changing one line")):
        lines.append(f"| **{prefix}** | | | | |")
        for task, name in names.items():
            values = build_values(rows, "seconds", task, kind)
            if any(values):
                lines.append(row(name, values, seconds))
    lines.append("| **Compiler memory, from scratch** | | | | |")
    for task in ("dev build", "release build"):
        lines.append(row(task.capitalize(), build_values(rows, "memory_mb", task, "from scratch"), megabytes))
    return lines


def scaling():
    lines = head("", *LANGUAGES, "Rattle with proofs")
    for task, name in (("check", "Check"), ("dev build", "Dev build")):
        for size, count in (("small", "1.5k"), ("medium", "15k"), ("large", "145k")):
            rows = load(f"builds-{size}")["rows"]
            lines.append(row(f"{name}, {count} lines", build_values(rows, "seconds", task, "leaf"), seconds))
    return lines


def main():
    text = README.read_text()
    for name, table in (("speed", speed), ("memory", memory), ("builds", builds), ("scaling", scaling)):
        lines = "\n".join(table())
        text, found = re.subn(
            rf"(<!-- {name} -->\n).*?(<!-- /{name} -->)", lambda match: f"{match[1]}{lines}\n{match[2]}", text, flags=re.S
        )
        if found != 1:
            raise SystemExit(f"README.md needs one <!-- {name} --> block")
    README.write_text(text)


if __name__ == "__main__":
    main()
