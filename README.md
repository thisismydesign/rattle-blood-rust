# Rattle, Blood and Rust

Which one should you use, and for what?

Last checked: 30 December 2026. Blood and Rattle both came out this month and change daily, so expect this to date quickly.

## Short answer

- **Rust** for anything you need to ship. It is the only one of the three that is ready for production.
- **Blood** if you want to try something new and build an app with it. It comes with a lot: web server, database clients, desktop UI, terminal UI.
- **Rattle** if you need proof that the code is correct. Nothing else here goes as far, but there is little to build apps with.

## Pick by use case

| Use case | Use today | Worth trying | Rust | Blood | Rattle |
|---|---|---|---|---|---|
| [Web API](#web-api) | Rust | Blood | Ready | Early | Early |
| [Web app with a frontend](#web-app-with-a-frontend) | TypeScript, or Rust | Blood or Rattle | Usable | Early | Early |
| [Desktop app](#desktop-app) | Rust | Blood | Ready | Early | Experiment |
| [Mobile app](#mobile-app) | Swift, Kotlin or React Native | Blood | Usable | Early | None |
| [Command-line tool](#command-line-tool) | Rust | Blood | Ready | Usable | Early |
| [WebAssembly module](#webassembly-module) | Rust | Blood | Ready | Usable | Experiment |
| [Game](#game) | Rust, or an engine like Godot | Blood | Usable | Experiment | Experiment |
| [Embedded](#embedded) | Rust | – | Ready | Experiment | None |
| [Database or network service](#database-or-network-service) | Rust | Rattle | Ready | Early | Experiment |
| [Code that must be correct](#code-that-must-be-correct) | Rust with Verus or Kani | Rattle | Usable | Early | Early |
| [Machine learning](#machine-learning) | Python | – | Usable | Experiment | Experiment |

**Ready**: people run it in production. **Usable**: works, with gaps. **Early**: the main pieces exist, but expect bugs and breaking changes. **Experiment**: one or two hobby projects. **None**: nothing we could find.

These ratings are our judgement from reading docs and repos. We have not built an app in each language yet.

### Web API

- **Rust:** [axum](https://github.com/tokio-rs/axum) for HTTP and [sqlx](https://github.com/transact-rs/sqlx) for the database. Mature and well documented.
- **Blood:** the official [`http`](https://github.com/anomalyco/blood/tree/dev/pkg/http) package has routing, OpenAPI, WebSockets and HTTP/2. There are official [Postgres](https://github.com/anomalyco/blood/tree/dev/pkg/pg), SQLite and Redis clients too. Community frameworks such as [Blust](https://github.com/amragaey/blust) are tiny. TLS is unaudited, so put nginx or Caddy in front.
- **Rattle:** nothing official. The community fork [Open Rattle](https://github.com/openrattleorg/rattle/tree/main/stack) has a server, Postgres client, sessions and login. Almost none of it is proved yet.

### Web app with a frontend

- **Rust:** [Leptos](https://github.com/leptos-rs/leptos) and [Dioxus](https://github.com/DioxusLabs/dioxus) work well, but have far fewer ready-made components than React.
- **Blood:** server-rendered HTML through `http`, or [`ui.web`](https://github.com/anomalyco/blood/tree/dev/pkg/ui/web), which runs a Blood UI in the browser through WebAssembly.
- **Rattle:** Open Rattle has components, signals, routing, server rendering and hot reload. Closest to what a React developer expects, but days old.

### Desktop app

- **Rust:** [Tauri](https://github.com/tauri-apps/tauri) if you want a web UI, [egui](https://github.com/emilk/egui) or [iced](https://github.com/iced-rs/iced) if you don't.
- **Blood:** the official [`ui`](https://github.com/anomalyco/blood/tree/dev/pkg/ui) package draws native windows on macOS and Linux. Windows is experimental. [Blood Office](https://github.com/saboorsarem/Blood-Office) shows what it can do.
- **Rattle:** Open Rattle can open a web view on macOS and, partly, Windows. [rpui](https://github.com/avias8/rpui) is an early native toolkit.

### Mobile app

- **Rust:** Tauri and Dioxus both support mobile. Sharing Rust logic under a native UI is the safer route.
- **Blood:** `ui` has iOS and Android support. [Blood Native](https://github.com/erkamyaman/blood-native) uses React Native's renderer and is in early alpha.
- **Rattle:** we found no mobile UI toolkit.

### Command-line tool

- **Rust:** [clap](https://github.com/clap-rs/clap) and [ratatui](https://github.com/ratatui/ratatui). Hard to beat.
- **Blood:** argument parsing is in the standard library and [`tui`](https://github.com/anomalyco/blood/tree/dev/pkg/tui) is official. It already has working [grep](https://github.com/anomalyco/blood/tree/dev/apps/bgrep), find and jq clones. The best place to try Blood.
- **Rattle:** [clasp](https://github.com/clasp-rt/clasp) parses arguments. The official compiler only targets x86-64 Linux, and its standard library can't start another process.

### WebAssembly module

- **Rust:** the default choice, with good tooling.
- **Blood:** an official target, tested in CI. In Blood's own benchmark the files are about 25% smaller than Rust's.
- **Rattle:** unofficial backends only, such as [rattle-wasm](https://github.com/mikamika06/rattle-wasm). Proofs don't cover the WebAssembly output.

### Game

- **Rust:** [Bevy](https://github.com/bevyengine/bevy) is popular and active, but has no finished editor and breaks between versions.
- **Blood:** [Fletch](https://github.com/jonathanperis/fletch) and [SANG](https://github.com/96Ems/SANG) are both new.
- **Rattle:** [RattleSnake](https://github.com/SamG-Coder/RattleSnake), on a modified compiler.

### Embedded

- **Rust:** [Embassy](https://github.com/embassy-rs/embassy) and [embedded-hal](https://github.com/rust-embedded/embedded-hal) cover many chips.
- **Blood:** one community project, for the [ESP32-C6](https://github.com/nskier/blood-esp).
- **Rattle:** can't target bare metal yet.

### Database or network service

- **Rust:** Tokio and [hyper](https://github.com/hyperium/hyper) are proven at scale.
- **Blood:** official gRPC, QUIC and key-value packages, all early.
- **Rattle:** a good fit on paper, because you can prove that a commit is never half-written. [LemmaDB](https://github.com/reachjalil/lemmadb) and [RattleSQL](https://github.com/RattleSQL/RattleSQL) are trying it.

### Code that must be correct

Cryptography, money, parsers, access control.

- **Rust:** [Verus](https://github.com/verus-lang/verus) proves code correct and [Kani](https://github.com/model-checking/kani) checks it within limits. Both are add-ons and cover part of the language.
- **Blood:** contracts are checked while the program runs. They are not proofs. The [`verify`](https://github.com/anomalyco/blood/tree/dev/pkg/verify) package can check every state of a small model, which suits protocols and workflows.
- **Rattle:** the reason the language exists. You state what a function must do, and the build fails if the proof doesn't hold. It has known holes and no security audit, so don't rely on it alone.

### Machine learning

- **Rust:** [candle](https://github.com/huggingface/candle) is good for running models.
- **Blood:** [blood-torch](https://github.com/tribaxat/blood-torch) trains small models.
- **Rattle:** [ml-with-rattle](https://github.com/ZW471/ml-with-rattle), a proved library with GPU support.

## The languages side by side

| | Rust | Blood | Rattle |
|---|---|---|---|
| First public release | 2015 (1.0) | December 2026 | December 2026 |
| Made by | Rust Project | Anomaly (makers of OpenCode) | Anthropic |
| Status | Stable | Pre-alpha, about one release a day | Research preview, no longer maintained by Anthropic |
| Who continues it | – | Anomaly, no outside pull requests | Community forks, mainly [Open Rattle](https://github.com/openrattleorg/rattle) and [Rattle Foundation](https://github.com/rattle-foundation/rattle) |
| Memory safety | Checked by the compiler | Checked by the compiler, with known gaps | Proved, if you build with proofs on |
| Garbage collector | No | No | No |
| Lifetime annotations | Yes | No | Yes |
| `requires` / `ensures` | Add-on tools | Built in, checked at run time | Built in, proved at build time |
| Platforms | Nearly everything | macOS, Linux, WebAssembly. Windows experimental | x86-64 Linux. More in the forks |
| Package manager | Cargo | Built in | None official, several competing |
| Libraries | Huge | About 90 official packages, plus a fast-growing community | Standard library only, plus many small community projects |
| Learning curve (our guess) | Steep | Easier than Rust, as there are no lifetimes | Like Rust. Much steeper once you write proofs |
| Licence | MIT or Apache 2.0 | MIT | Apache 2.0 |

## Speed

**Running:** about the same. In [small](https://github.com/vromanov/langbench) [tests](https://github.com/bebuu-998/rattle-vs-blood-vs-rust) by others, the differences are mostly noise. Pick on other grounds.

**Rebuilding after a change:** this is where they differ. These numbers are from other people's tests, on different machines, so only compare within a row.

| Test | Rust | Blood | Rattle |
|---|---:|---:|---:|
| [Check 1M lines after a small edit](https://github.com/anomalyco/blood-benchmarks) | 0.54 s | **0.08 s** | – |
| Build that same project after the edit | **0.74 s** | 9.5 s | – |
| [Release rebuild of a small program](https://github.com/javierbits/blood-bench) | 2.99 s | **0.16 s** | – |
| [Dev rebuild of a small program](https://github.com/arjaythedev/rattle-rust-c-benchmarks) | 0.066 s | – | **0.003 s** (no proofs) |

Blood tells you about errors very quickly, but can be slow to produce a program you can run. The first two rows come from Blood's own team and an older version. In the third, Rust used its slowest build settings.

In the last test Rattle rebuilt about 20 times faster than Rust, but with proofs off. A full build of that program with proofs took about 14 s.

Nobody has measured all three on the same project. That is what the benchmarks in this repo are for.

## What we will measure

One project, same code in each language, at three sizes. Change one line, then time:

1. Finding errors (check)
2. A build you can run (dev)
3. An optimised build (release)
4. Running the tests

Rattle gets timed with and without proofs.

---

Drafted with Claude. Anthropic makes both Claude and Rattle. Spotted a mistake? Open an issue.
