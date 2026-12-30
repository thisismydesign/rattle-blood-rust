# Rattle vs Blood vs Rust

Same programs, same machine. December 2026.

[Results](#results) · [Features](#features) · [Use cases](#use-cases) · [Ecosystem](#ecosystem)

## Results

<!-- results -->
| | | Rust | Blood | Rattle |
|---|---|---:|---:|---:|
| Web server, requests per second | Get one product | 170k | 197k | 194k |
|  | List 100 products | 51k | 90k | 60k |
|  | Place an order | 154k | 197k | 185k |
|  | List 20 from Postgres, one user | 24k | 34k | 25k |
| Everyday jobs, time | Summarize 200 MB of server logs | 167 ms | 78 ms | 83 ms |
|  | The same on 8 threads | 84 ms | 42 ms | 51 ms |
|  | Sort a CSV of 500,000 orders | 374 ms | 327 ms | 174 ms |
|  | Update a 19 MB JSON file | 42 ms | 29 ms | 70 ms |
|  | Search 5,000 files for a word | 32 ms | 29 ms | 38 ms |
|  | Shrink a 24-megapixel photo | 151 ms | 155 ms | 132 ms |
|  | Start and exit | 0.4 ms | 0.36 ms | 0.17 ms |
| Memory used | Web server | 6.0 MB | 4.3 MB | 1.4 MB |
|  | Summarize 200 MB of server logs | 59 MB | 56 MB | 31 MB |
|  | Sort a CSV of 500,000 orders | 150 MB | 98 MB | 136 MB |
|  | Update a 19 MB JSON file | 68 MB | 61 MB | 111 MB |
|  | Shrink a 24-megapixel photo | 213 MB | 140 MB | 211 MB |
| Program size | Web server | 2.8 MB | 2.1 MB | 0.98 MB |
|  | Everyday jobs | 0.57 MB | 0.61 MB | 0.39 MB |
| Build the web server | Dev, from scratch | 6.7 s | 2.1 s | 73 ms |
|  | Dev, one line changed | 201 ms | 281 ms | 74 ms |
|  | Release, from scratch | 9.4 s | 3.7 s | 329 ms |
|  | Release, one line changed | 1.2 s | 426 ms | 329 ms |
| 15,000 lines, one line changed | Check for errors | 83 ms | 37 ms | – |
|  | Dev build | 132 ms | 183 ms | 20 ms |
|  | Release build | 558 ms | 339 ms | 116 ms |
|  | Build and run tests | 131 ms | 28 ms | 258 ms |
|  | Dev build with proofs | – | – | 5.9 s |
|  | Compiler memory | 192 MB | 285 MB | 83 MB |
|  | Compiler memory with proofs | – | – | 1,648 MB |
| 145,000 lines, one line changed | Check for errors | 795 ms | 60 ms | – |
|  | Dev build | 1.1 s | 466 ms | 137 ms |
|  | Release build | 4.3 s | 639 ms | 466 ms |
|  | Build and run tests | 1.2 s | 55 ms | 2.4 s |
|  | Dev build with proofs | – | – | 49 s |
|  | Compiler memory | 763 MB | 749 MB | 294 MB |
|  | Compiler memory with proofs | – | – | 8,418 MB |
<!-- /results -->

Release builds, unless it says dev. Rattle is without proofs, unless it says with proofs. [How it's measured](benchmarks/README.md).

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
