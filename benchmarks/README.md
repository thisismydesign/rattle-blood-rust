# How it's measured

All results are medians. The raw numbers are in [`results/`](../results), with the compiler versions and the machine.

## Web server

[`web/`](web) has the same small shop API for each language. `web.py` checks that all three give the same answers, then load-tests them.

| Request | What it does |
|---|---|
| Get one product | Finds a product in memory and returns it as JSON |
| List 100 products | Returns 7.6 KB of JSON |
| Place an order | Reads an order from JSON, adds up the prices and returns a receipt |
| List 20 from Postgres | Queries a table of 10,000 products |

- Each server gets one CPU core. `wrk` sends requests from other cores for 2 seconds, 5 times.
- The first three get 64 connections. The Postgres one gets a single connection, since each server has one connection to the database.
- Libraries: [axum](https://github.com/tokio-rs/axum) and [sqlx](https://github.com/transact-rs/sqlx) for Rust, the official [`http`](https://github.com/anomalyco/blood/tree/dev/pkg/http) and [`pg`](https://github.com/anomalyco/blood/tree/dev/pkg/pg) for Blood, and [rattle-http](https://github.com/omnet-systems/rattle-http) and [Open Rattle's `postgres`](https://github.com/openrattleorg/rattle/tree/main/stack/postgres) for Rattle.
- rattle-http sends more headers than the other two.
- Building it from scratch includes compiling the libraries, but not downloading them. Rust's debug info is off, because Blood and Rattle dev builds don't have any.

## Everyday jobs

`programs.py` runs [`programs/`](programs) 15 times in random order, on files made by `inputs.py`. Every language has to give the same output.

| Job | What it does |
|---|---|
| Summarize server logs | Reads 8 access logs with 1 million lines. Finds the 10 most popular pages, the number of visitors and the errors |
| Sort a CSV | Reads 500,000 orders, sorts them by country, date and number, and writes a new file |
| Update a JSON file | Reads 50,000 products, drops those out of stock, raises the prices and writes a new file |
| Search files | Looks for a word in 5,000 text files in 100 folders, 50 MB in all |
| Shrink a photo | Blurs an uncompressed photo a little and shrinks it to a quarter of its width and height |

- Files are read from and written to memory, so the disk doesn't matter.
- Rust and Rattle compile the same source, apart from the JSON library: [serde_json](https://github.com/serde-rs/json) for Rust and [Open Rattle's `json`](https://github.com/openrattleorg/rattle/tree/main/stack/json) for Rattle. Blood has JSON in its standard library.
- The Blood version finds fields in logs and CSV by position. The other two split each line into parts.
- All three compile for x86-64-v3, the default in Blood and Rattle.
- Blood and Rattle check for integer overflow in release builds. Rust doesn't.
- Rust uses the system's memory allocator. Rattle has its own.
- Rust's hash map resists attacks that use colliding keys. Blood's default one doesn't.

## Large projects

`generate.py` writes the same program for each language, with about 15,000 or 145,000 lines. It has structs, enums, strings, lists, loops and one test per module. `builds.py` times builds after changing one line in a function that only one other place uses. After every edit it checks that all programs print the same new number.

- `blood test` skips tests whose results can't have changed. Rust and Rattle run them all.
- Each edit is timed 5 times at 15,000 lines and 3 times at 145,000.
- Rust's debug info is off, because Blood and Rattle dev builds don't have any.
- Proofs start again from nothing on every build. The program has no contracts, so they only cover the rules that every Rattle program has to meet, such as memory safety.
- The code has no dependencies, macros or async. Real projects often have a lot of these, and they slow Rust down.
- Compiler memory is for the biggest process.

## Run it

You need Linux on x86-64, Python 3, `rustup`, `clang`, `wrk`, Postgres, `zstd` and GNU `time`. `setup.sh` downloads the exact compilers and libraries that the results use.

```sh
eval "$(benchmarks/setup.sh ~/rattle-blood-rust-tools)"
python3 benchmarks/programs.py
python3 benchmarks/web.py
python3 benchmarks/builds.py medium --runs 5
python3 benchmarks/builds.py large --runs 3 --clean-runs 1 --edits leaf --skip "release build with proofs"
python3 benchmarks/tables.py   # updates README.md
```

Run them one at a time on a computer that isn't doing anything else.

## On GitHub

[The workflow](../.github/workflows/benchmarks.yml) runs the same benchmarks on GitHub's computers after each change to them. Its summary compares those numbers with the ones in `results/`. It leaves out proofs at 145,000 lines, which need more memory than those computers have.
