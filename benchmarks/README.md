# How it's measured

All results are medians. The raw numbers are in [`results/`](../results), with the compiler versions and the machine.

## Speed and memory

`programs.py` runs [`programs/`](programs) 15 times in random order. Every language has to print the same answers.

| Task | What it does |
|---|---|
| Count words | Builds a text of 6 million words and counts each one with a hash map |
| Sort | Fills a list with 10 million random 64-bit integers and sorts it |
| Hash map | 5 million inserts, then 10 million lookups |
| Binary trees | Builds, walks and frees a tree of 1 million nodes, 10 times |
| Matrix multiply | Two 1024 × 1024 matrices of 64-bit floats, with plain loops |
| Number crunching | Collatz sequences for 8 million numbers, on 8 threads |
| Start and exit | Prints one line |

- Each program uses its language's standard library. Rust and Rattle compile the same source file.
- All three compile for x86-64-v3, the default in Blood and Rattle.
- Blood and Rattle check for integer overflow in release builds. Rust doesn't.
- Rust uses the system's memory allocator. Rattle has its own.
- Rust's hash map resists attacks that use colliding keys. Blood's default one doesn't.
- Blood sorts with `sort_u64`. Its general `sort` took about 1.6 s here.

## Web server

`web.py` runs the servers in [`web/`](web). Each one reads a name from the URL and answers with JSON. It gets one CPU core, and `wrk` sends requests from six others over 64 connections, for 3 seconds, 5 times.

rattle-http sends more headers than the other two. It is a community project.

## Build and test

`generate.py` writes the same program for each language, with about 1,500, 15,000 or 145,000 lines. It has structs, enums, strings, lists, loops and one test per module. `builds.py` times builds from scratch and after changing one line in a function that only one other place uses. After every edit it checks that all programs print the same new number.

- From scratch means no build output or cache. Rust and Rattle come with a compiled standard library. Blood compiles the parts it needs.
- `blood test` skips tests whose results can't have changed. Rust and Rattle run them all.
- Each edit is timed 7 times at 1,500 lines, 5 times at 15,000 and 3 times at 145,000.
- Rust's debug info is off, because Blood and Rattle dev builds don't have any.
- Proofs start again from nothing on every build. The program has no contracts, so they only cover the rules that every Rattle program has to meet, such as memory safety.
- The code has no dependencies, macros or async. Real projects often have a lot of these, and they slow Rust down.
- Rattle can keep its compiler running between builds. That is a row of its own.
- Compiler memory is for the biggest process.

## Run it

You need Linux, Python 3, `cargo`, `blood`, `clang`, `wrk` and GNU `time`, and:

| Variable | Folder |
|---|---|
| `RATTLE_HOME` | A prebuilt Rattle with `bin/rattle`, `bin/rattle-run` and `lib/` |
| `RATTLE_SOURCE` | `rattle/` in a [Rattle](https://github.com/anthropics/rattle) checkout, for its test runner |
| `RATTLE_HTTP` | A [rattle-http](https://github.com/omnet-systems/rattle-http) checkout |

```sh
python3 benchmarks/programs.py
python3 benchmarks/web.py
python3 benchmarks/builds.py small
python3 benchmarks/builds.py medium --runs 5
python3 benchmarks/builds.py large --runs 3 --clean-runs 1 --edits leaf --skip "release build with proofs"
python3 benchmarks/tables.py   # updates README.md
```

Run them one at a time on a computer that isn't doing anything else.
