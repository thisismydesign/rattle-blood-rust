"""Writes the results table into README.md from the files in results/.

    python3 benchmarks/tables.py
"""

import json
import re
from statistics import median

from common import HERE, LANGUAGES, RESULTS

README = HERE.parent / "README.md"


def load(folder, name):
    return json.loads((folder / f"{name}.json").read_text())


def number(value):
    """Three digits at most."""
    return f"{value:,.0f}" if value >= 10 else f"{value:.1f}" if value >= 1 else f"{value:.2g}"


def seconds(value):
    return f"{number(value)} s" if value >= 1 else f"{number(value * 1000)} ms"


def megabytes(value):
    return f"{number(value)} MB"


def per_second(value):
    return f"{number(value / 1000)}k"


def line(name, rows, field, show, **wanted):
    """One row: its name, how to show a value, and the middle value for each language."""
    cells = []
    for language in LANGUAGES:
        values = [row[field] for row in rows if row["language"] == language and all(row[k] == v for k, v in wanted.items())]
        cells.append(median(values) if values else None)
    return name, show, cells


def sections(folder=RESULTS):
    web, jobs = load(folder, "web"), load(folder, "programs")
    yield "Web server (requests per second)", [
        line("Get one product", web["rows"], "one", per_second),
        line("List 100 products", web["rows"], "list", per_second),
        line("Place an order", web["rows"], "order", per_second),
        line("List 20 from Postgres, one user", web["rows"], "stored", per_second),
    ]
    names = {
        "logs": "Summarize 200 MB of server logs", "logs-threads": "The same on 8 threads", "csv": "Sort a CSV of 500,000 orders",
        "json": "Update a 19 MB JSON file", "search": "Search 5,000 files for a word", "photo": "Shrink a 24-megapixel photo",
        "start": "Start and exit",
    }
    yield "Everyday jobs (time)", [line(name, jobs["rows"], "seconds", seconds, task=task) for task, name in names.items()]
    yield "Memory used", [line("Web server", web["rows"], "memory_mb", megabytes)] + [
        line(names[task], jobs["memory"], "memory_mb", megabytes, task=task) for task in ("logs", "csv", "json", "photo")
    ]
    yield "Program size", [
        (name, megabytes, [report["stripped_bytes"][language] / 1e6 for language in LANGUAGES])
        for name, report in (("Web server", web), ("Everyday jobs", jobs))
    ]
    yield "Build the web server", [
        line(f"{name}, {kind}", web["builds"], "seconds", seconds, mode=mode, kind=kind)
        for mode, name in (("dev", "Dev"), ("release", "Release")) for kind in ("from scratch", "one line changed")
    ]
    for size, title in (("medium", "15,000-line project (one line changed)"), ("large", "145,000-line project (one line changed)")):
        rows = load(folder, f"builds-{size}")["rows"]
        tasks = {"check": "Check for errors", "dev build": "Dev build", "release build": "Release build", "test": "Build and run tests"}
        lines = [line(name, rows, "seconds", seconds, task=task, kind="leaf") for task, name in tasks.items()]
        lines.append(line("Dev build with proofs", rows, "seconds", seconds, task="dev build with proofs", kind="leaf"))
        lines.append(line("Compiler memory", rows, "memory_mb", megabytes, task="dev build", kind="from scratch"))
        lines.append(line("Compiler memory with proofs", rows, "memory_mb", megabytes, task="dev build with proofs", kind="from scratch"))
        yield title, lines


def main():
    # HTML, because a Markdown table can't have title rows in a bigger font.
    lines = ["<table>"]
    for title, rows in sections():
        languages = "".join(f'<th align="right">{language}</th>' for language in LANGUAGES)
        lines.append(f'<tr><th align="left"><h3>{title}</h3></th>{languages}</tr>')
        for name, show, values in rows:
            cells = ["–" if value is None else show(value) for value in values]
            lines.append(f"<tr><td>{name}</td>" + "".join(f'<td align="right">{cell}</td>' for cell in cells) + "</tr>")
    table = "\n".join([*lines, "</table>"])
    text, found = re.subn(
        r"(<!-- results -->\n).*?(<!-- /results -->)", lambda match: f"{match[1]}{table}\n{match[2]}", README.read_text(), flags=re.S
    )
    if found != 1:
        raise SystemExit("README.md needs one <!-- results --> block")
    README.write_text(text)


if __name__ == "__main__":
    main()
