"""Compares the results in results/ with those from another computer, as Markdown.

    python3 benchmarks/compare.py FOLDER

🔺 marks a language that did at least 1.5 times better or worse against Rust than in results/.
"""

import sys
from pathlib import Path

from common import LANGUAGES, RESULTS
from tables import load, sections


def main():
    other = Path(sys.argv[1])
    for name, folder in (("Here", RESULTS), ("There", other)):
        for file in ("web", "programs", "builds-medium", "builds-large"):
            print(f"- {name}, {file}: {load(folder, file)['machine']}")
    for (title, ours), (_, theirs) in zip(sections(), sections(other)):
        print(f"\n### {title}\n\n| | {' | '.join(f'{l}, here | {l}, there' for l in LANGUAGES)} |")
        print("|---|" + "---:|" * 2 * len(LANGUAGES))
        for (name, show, here), (_, _, there) in zip(ours, theirs):
            cells = []
            for a, b in zip(here, there):
                changed = ""
                if None not in (a, b, here[0], there[0]):
                    ratio = (a / here[0]) / (b / there[0])
                    changed = "" if 1 / 1.5 < ratio < 1.5 else " 🔺"
                cells += ["–" if a is None else show(a), "–" if b is None else show(b) + changed]
            print(f"| {name} | {' | '.join(cells)} |")


if __name__ == "__main__":
    main()
