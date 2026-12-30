# Benchmarks

How long do you wait after changing one line?

**Status:** the code works, but we have not run it for real yet. There are no results.

## What gets timed

| Task | Rust | Blood | Rattle |
|---|---|---|---|
| Find errors | `cargo check` | `blood check` | No separate command |
| Dev build | `cargo build` | `blood build --dev` | `rattle build --unproved`, both kept running and restarted |
| Release build | `cargo build --release` | `blood build --release` | `rattle build --unproved -O3` |
| Test | `cargo test` | `blood test` | Needs proofs, not done yet |

Each one is timed after two kinds of edit:

- **Leaf:** change a function that nothing else depends on.
- **Shared:** change a function that every module uses.

## The program

`generate.py` writes the same program for each language, at about 1,500, 15,000 and 145,000 lines. It has structs, enums, strings, lists and loops. Rust and Rattle compile the same source files.

After every edit, the runner checks that all the programs print the same new number.

## Run it

You need Python 3, `cargo`, `blood` and `clang`. For Rattle, set `RATTLE_HOME` to an unpacked [prebuilt compiler](https://github.com/oh-meh/rattle-unofficial-build/releases).

```sh
python3 benchmarks/run.py small --runs 1   # does everything work?
python3 benchmarks/run.py small            # 10 edits of each kind
python3 benchmarks/run.py medium
python3 benchmarks/run.py large
```

Use a computer that isn't doing anything else. Results go to `results/`, and the generated programs to `~/.cache/rattle-blood-rust`.

## Good to know

- Rust's debug info is off, because Blood and Rattle dev builds don't have any.
- Rattle's fastest mode keeps the compiler running. Rust and Blood start again each time, so we time Rattle both ways.
- The program is generated. It has no dependencies, macros or async code, and few generics. Real Rust projects often have a lot of these, and they slow it down.

## Still to do

- Rattle with proofs on. This matters most, since proofs are the reason to use it.
- A small real app in each language, once we agree on the use cases.
