# Rattle vs Blood vs Rust

Same programs, same machine. December 2026.

[Speed](#speed) · [Memory and size](#memory-and-size) · [Build and test](#build-and-test) · [Features](#features) · [Use cases](#use-cases) · [Ecosystem](#ecosystem)

## Speed

<!-- speed -->
|  | Rust | Blood | Rattle |
|---|---:|---:|---:|
| Web server, requests/s | 174k | **200k** | **201k** |
| Web server, slowest 1% | 0.36 ms | 0.39 ms | **0.32 ms** |
| Count words, 6M words | 209 ms | **134 ms** | 142 ms |
| Sort 10M integers | **125 ms** | **123 ms** | **125 ms** |
| Hash map, 5M entries | 826 ms | 322 ms | **239 ms** |
| Binary trees, 10M nodes | 228 ms | 88 ms | **70 ms** |
| Matrix multiply, 1024 × 1024 | 91 ms | **83 ms** | **80 ms** |
| Number crunching, 8 threads | **112 ms** | 189 ms | 176 ms |
| Start and exit | 0.42 ms | 0.33 ms | **0.16 ms** |
<!-- /speed -->

**Bold**: best, or within 5% of it. Release builds. Rattle without proofs. Web server on one CPU core: [axum](https://github.com/tokio-rs/axum), Blood's [`http`](https://github.com/anomalyco/blood/tree/dev/pkg/http), [rattle-http](https://github.com/omnet-systems/rattle-http).

## Memory and size

<!-- memory -->
| Peak memory | Rust | Blood | Rattle |
|---|---:|---:|---:|
| Web server | 4.1 MB | 2.6 MB | **0.7 MB** |
| Count words, 6M words | **62 MB** | 181 MB | **59 MB** |
| Sort 10M integers | **79 MB** | 187 MB | **77 MB** |
| Hash map, 5M entries | 206 MB | 180 MB | **147 MB** |
| Binary trees, 10M nodes | 34 MB | **18 MB** | **18 MB** |
| Matrix multiply, 1024 × 1024 | 26 MB | 31 MB | **25 MB** |
| Start and exit | 2.1 MB | 2.1 MB | **0.4 MB** |
| Program size on disk | 400 KB | 408 KB | **205 KB** |
<!-- /memory -->

## Build and test

15,000 lines of code:

<!-- builds -->
|  | Rust | Blood | Rattle | Rattle with proofs |
|---|---:|---:|---:|---:|
| **From scratch** | | | | |
| Check for errors | **209 ms** | 245 ms | – | – |
| Dev build | 358 ms | 472 ms | **19 ms** | 5.86 s |
| Release build | 544 ms | 770 ms | **116 ms** | 5.96 s |
| Build and run tests | 400 ms | 436 ms | **261 ms** | – |
| **After changing one line** | | | | |
| Check for errors | 83 ms | **37 ms** | – | – |
| Dev build | 132 ms | 183 ms | **20 ms** | 5.91 s |
| Dev build, compiler kept running | – | – | 6.1 ms | – |
| Release build | 558 ms | 339 ms | **116 ms** | 5.91 s |
| Build and run tests | 131 ms | **28 ms** | 258 ms | – |
| **Compiler memory, from scratch** | | | | |
| Dev build | 192 MB | 285 MB | **83 MB** | 1,648 MB |
| Release build | 202 MB | 299 MB | **189 MB** | 1,665 MB |
<!-- /builds -->

After changing one line, by project size:

<!-- scaling -->
|  | Rust | Blood | Rattle | Rattle with proofs |
|---|---:|---:|---:|---:|
| Check, 1.5k lines | 41 ms | **37 ms** | – | – |
| Check, 15k lines | 83 ms | **37 ms** | – | – |
| Check, 145k lines | 795 ms | **60 ms** | – | – |
| Dev build, 1.5k lines | 52 ms | 134 ms | **7.6 ms** | 2.29 s |
| Dev build, 15k lines | 132 ms | 183 ms | **20 ms** | 5.91 s |
| Dev build, 145k lines | 1.09 s | 466 ms | **137 ms** | 49 s |
<!-- /scaling -->

[How it's measured](benchmarks/README.md).

## Features

✅ yes · 🟡 partly or early · ❌ no

### Safety and correctness

| | Rust | Blood | Rattle |
|---|---|---|---|
| Memory safety | ✅ compiler | 🟡 compiler, known gaps | ✅ proved |
| No data races | ✅ compiler | 🟡 compiler, known gaps | ✅ proved |
| `unsafe` code proved safe | 🟡 add-ons | ❌ | ✅ |
| `requires` / `ensures` | 🟡 add-ons | 🟡 at run time | ✅ proved at build time |
| Proof of correctness | 🟡 [Verus](https://github.com/verus-lang/verus), [Kani](https://github.com/model-checking/kani) | ❌ | ✅ |
| Proof it never panics | 🟡 add-ons | ❌ | ✅ |
| Proof the compiled program matches | ❌ | ❌ | ✅ |
| Model checking | 🟡 [Kani](https://github.com/model-checking/kani), [Loom](https://github.com/tokio-rs/loom) | ✅ [`verify`](https://github.com/anomalyco/blood/tree/dev/pkg/verify) | ❌ |
| Overflow checks in release builds | 🟡 opt-in | ✅ | ✅ |
| Limits on what packages can access | ❌ | ✅ | ❌ |

Rattle's proofs run only in builds with proofs on, and have [known holes](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md).

### Language

| | Rust | Blood | Rattle |
|---|---|---|---|
| No garbage collector | ✅ | ✅ | ✅ |
| No lifetime annotations | ❌ | ✅ | ❌ |
| Compiles Rust code | ✅ | ❌ | 🟡 [Rust dialect](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md) |
| Async or structured concurrency | ✅ | ✅ | ✅ |
| Macros | ✅ | 🟡 `@derive` only | 🟡 no procedural macros |
| Calls C | ✅ | ✅ | 🟡 not covered by proofs |

### Tools

| | Rust | Blood | Rattle |
|---|---|---|---|
| Package manager | ✅ | ✅ | 🟡 community |
| Formatter | ✅ | ✅ | ✅ |
| Editor support | ✅ | ✅ | 🟡 community |
| Fuzzing | 🟡 add-on | ✅ | ❌ |
| Linux | ✅ | ✅ | 🟡 x86-64 only |
| macOS | ✅ | ✅ | 🟡 community |
| Windows | ✅ | 🟡 | 🟡 |
| WebAssembly | ✅ | ✅ | 🟡 community |

## Use cases

✅ ready · 🟡 early · ❌ none found

| | Rust | Blood | Rattle |
|---|:---:|:---:|:---:|
| [Web app](#web-app) | ✅ | 🟡 | 🟡 |
| [Desktop app](#desktop-app) | ✅ | 🟡 | 🟡 |
| [Mobile app](#mobile-app) | 🟡 | 🟡 | ❌ |
| [Command-line tool](#command-line-tool) | ✅ | 🟡 | 🟡 |
| [Game](#game) | 🟡 | 🟡 | 🟡 |
| [Database or network service](#database-or-network-service) | ✅ | 🟡 | 🟡 |

### Web app

| | Rust | Blood | Rattle |
|---|---|---|---|
| Server | ✅ [axum](https://github.com/tokio-rs/axum) | 🟡 [`http`](https://github.com/anomalyco/blood/tree/dev/pkg/http), [Vein](https://github.com/psnwd/vein) | 🟡 [rattle-http](https://github.com/omnet-systems/rattle-http), [`server`][rattle-stack] |
| Full framework | 🟡 [Loco](https://github.com/loco-rs/loco) | 🟡 [Artery](https://github.com/DavideCarvalho/artery) | 🟡 [Open Rattle stack][rattle-stack] |
| Frontend | ✅ [Leptos](https://github.com/leptos-rs/leptos), [Dioxus](https://github.com/DioxusLabs/dioxus) | 🟡 [`ui.web`](https://github.com/anomalyco/blood/tree/dev/pkg/ui/web) | 🟡 [`ui-web`][rattle-stack], built with rustc |
| Postgres | ✅ [sqlx](https://github.com/transact-rs/sqlx) | 🟡 [`pg`](https://github.com/anomalyco/blood/tree/dev/pkg/pg) | 🟡 [`postgres`][rattle-stack] |
| ORM | ✅ [Diesel](https://github.com/diesel-rs/diesel), [SeaORM](https://github.com/SeaQL/sea-orm) | 🟡 [clot](https://github.com/elcoosp/clot) | ❌ |
| Login | ✅ [axum-login](https://github.com/maxcountryman/axum-login) | 🟡 [`jwt`](https://github.com/anomalyco/blood/tree/dev/pkg/jwt) | 🟡 [`auth`, `openid`][rattle-stack] |
| WebSockets | ✅ [tungstenite](https://github.com/snapview/tungstenite-rs) | 🟡 [`http`](https://github.com/anomalyco/blood/tree/dev/pkg/http) | 🟡 [`ws`][rattle-stack] |
| HTTPS | ✅ [rustls](https://github.com/rustls/rustls) | 🟡 [`tls`](https://github.com/anomalyco/blood/tree/dev/pkg/tls), unaudited | 🟡 [`tls`][rattle-stack], unaudited |

### Desktop app

| | Rust | Blood | Rattle |
|---|---|---|---|
| Native UI | ✅ [egui](https://github.com/emilk/egui), [iced](https://github.com/iced-rs/iced) | 🟡 [`ui`](https://github.com/anomalyco/blood/tree/dev/pkg/ui) | 🟡 [rpui](https://github.com/avias8/rpui) |
| Web-based UI | ✅ [Tauri](https://github.com/tauri-apps/tauri) | 🟡 [Oxy](https://github.com/mysbryce/oxy) | 🟡 [`ui-desktop`][rattle-stack] |

### Mobile app

| | Rust | Blood | Rattle |
|---|---|---|---|
| iOS and Android | 🟡 [Tauri](https://github.com/tauri-apps/tauri), [Dioxus](https://github.com/DioxusLabs/dioxus) | 🟡 [`ui`](https://github.com/anomalyco/blood/tree/dev/pkg/ui), [Blood Native](https://github.com/erkamyaman/blood-native) | ❌ |

### Command-line tool

| | Rust | Blood | Rattle |
|---|---|---|---|
| Arguments | ✅ [clap](https://github.com/clap-rs/clap) | ✅ built in | 🟡 [clasp](https://github.com/clasp-rt/clasp) |
| Terminal UI | ✅ [ratatui](https://github.com/ratatui/ratatui) | 🟡 [`tui`](https://github.com/anomalyco/blood/tree/dev/pkg/tui), [batatui](https://github.com/orhun/batatui) | 🟡 [`ui-terminal`][rattle-stack] |
| Start other programs | ✅ built in | ✅ built in | ❌ |

### Game

| | Rust | Blood | Rattle |
|---|---|---|---|
| Engine | 🟡 [Bevy](https://github.com/bevyengine/bevy) | 🟡 [Fletch](https://github.com/jonathanperis/fletch), [SANG](https://github.com/96Ems/SANG) | 🟡 [RattleSnake](https://github.com/SamG-Coder/RattleSnake) |

### Database or network service

| | Rust | Blood | Rattle |
|---|---|---|---|
| Async runtime | ✅ [Tokio](https://github.com/tokio-rs/tokio) | ✅ built in | 🟡 [`runtime`][rattle-stack] |
| gRPC | ✅ [tonic](https://github.com/hyperium/tonic) | 🟡 [`grpc`](https://github.com/anomalyco/blood/tree/dev/pkg/grpc) | ❌ |
| QUIC | ✅ [quinn](https://github.com/quinn-rs/quinn) | 🟡 [`quic`](https://github.com/anomalyco/blood/tree/dev/pkg/quic) | 🟡 [`http3`][rattle-stack] |
| Storage engine | ✅ [redb](https://github.com/cberner/redb), [fjall](https://github.com/fjall-rs/fjall) | 🟡 [`kv`](https://github.com/anomalyco/blood/tree/dev/pkg/kv) | 🟡 [LemmaDB](https://github.com/reachjalil/lemmadb), [RattleSQL](https://github.com/RattleSQL/RattleSQL) |

## Ecosystem

| | Rust | Blood | Rattle |
|---|---|---|---|
| First release | 2015 (1.0) | December 2026 | December 2026 |
| Status | Stable | Pre-alpha | Research preview |
| Made by | Rust Project | Anomaly | Anthropic |
| Maintained by | Rust Project | Anomaly | Community forks: [Open Rattle](https://github.com/openrattleorg/rattle), [Rattle Foundation](https://github.com/rattle-foundation/rattle) |
| Official libraries | Standard library | Standard library and about 90 packages | Standard library |
| Community libraries | 430,000 on [crates.io](https://crates.io) | [awesome-blood](https://github.com/hashgraph-online/awesome-blood) | [awesome-rattle](https://github.com/mikamika06/awesome-rattle) |
| GitHub stars | 123k | 27k | 34k |
| Licence | MIT or Apache 2.0 | MIT | Apache 2.0 |

---

Made with Claude. Anthropic makes both Claude and Rattle.

[rattle-stack]: https://github.com/openrattleorg/rattle/tree/main/stack
