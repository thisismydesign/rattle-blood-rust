"""Writes the files that the everyday jobs work on. The same files every time."""

import json
import random
import sys
from pathlib import Path

WORDS = """account address amount backup balance batch bucket buffer cache cart catalog charge checkout client column
commit config country coupon customer database default delivery deploy detail discount email error event export filter
handler import index invoice item job key label language limit list login message metric migration model notice number
option order page password payment permission price product profile queue record refund region release report request
response result retry return review role route schema search secret server session setting shipping signal status stock
store subscription summary table task tax template tenant thread ticket token total update upload user value vendor
version visitor warehouse webhook widget window worker""".split()
BROWSERS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 19_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.1 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (X11; Linux x86_64; rv:146.0) Gecko/20100101 Firefox/146.0",
]


def logs(folder, pick):
    """One access log for each of 8 days, 1 million lines and about 200 MB together."""
    folder.mkdir()
    pages = ["/", "/cart", "/checkout", "/login", "/search"] + [f"/products/{n}" for n in range(5000)]
    weights = [1 / (n + 1) for n in range(len(pages))]
    for day in range(8):
        with open(folder / f"day{day}.log", "w") as file:
            for n, page in enumerate(pick.choices(pages, weights, k=125_000)):
                seconds = n * 86400 // 125_000
                clock = f"{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}"
                visitor = pick.randrange(60_000)
                status = pick.choices((200, 304, 404, 500, 503), (90, 6, 3, 0.7, 0.3))[0]
                file.write(
                    f"10.{visitor >> 16}.{visitor >> 8 & 255}.{visitor & 255} - - [{day + 10}/Dec/2026:{clock} +0000] "
                    f'"GET {page} HTTP/1.1" {status} {pick.randrange(300, 60_000)} "https://shop.example/" "{pick.choice(BROWSERS)}"\n'
                )


def orders(path, pick):
    """A CSV export of 500,000 orders."""
    countries = ["Austria", "Brazil", "Canada", "France", "Germany", "Hungary", "India", "Japan", "Kenya", "Spain"]
    with open(path, "w") as file:
        file.write("id,date,customer,country,cents\n")
        for n in range(500_000):
            date = f"2026-{pick.randrange(1, 13):02}-{pick.randrange(1, 29):02}"
            customer = f"{pick.choice(WORDS)}.{pick.choice(WORDS)}{pick.randrange(100)}"
            file.write(f"{n + 1},{date},{customer},{pick.choice(countries)},{pick.randrange(500, 50_000)}\n")


def products(path, pick):
    """A JSON export of 50,000 products."""
    items = [
        {
            "id": n + 1,
            "name": " ".join(pick.choices(WORDS, k=3)),
            "description": " ".join(pick.choices(WORDS, k=30)) + ' "best seller"\nSize: 10 × 20 cm',
            "cents": pick.randrange(100, 100_000),
            "stock": max(0, pick.randrange(-20, 200)),
            "tags": pick.choices(WORDS, k=4),
        }
        for n in range(50_000)
    ]
    path.write_text(json.dumps(items, ensure_ascii=False))


def project(folder, pick):
    """A project of 5,000 text files in 100 folders, about 50 MB."""
    for n in range(5000):
        path = folder / f"part{n % 100:02}" / f"file{n:04}.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [" ".join(pick.choices(WORDS, k=6)) for _ in range(230)]
        if n % 7 == 0:
            lines[pick.randrange(230)] += " timeout"
        path.write_text("\n".join(lines) + "\n")


def photo(path, pick):
    """A 24-megapixel photo as uncompressed RGB."""
    width, height = 6000, 4000
    noise = pick.randbytes(width * 3 + height)
    with open(path, "wb") as file:
        file.write(f"P6\n{width} {height}\n255\n".encode())
        for y in range(height):
            file.write(noise[y : y + width * 3])


def write(folder):
    folder.mkdir(parents=True)
    pick = random.Random(1)
    logs(folder / "logs", pick)
    orders(folder / "orders.csv", pick)
    products(folder / "products.json", pick)
    project(folder / "project", pick)
    photo(folder / "photo.ppm", pick)


if __name__ == "__main__":
    write(Path(sys.argv[1]))
