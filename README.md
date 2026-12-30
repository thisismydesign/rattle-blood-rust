# Rattle vs Blood vs Rust

Comparison of languages: Rust 1.100.0, Blood 0.0.28 and Rattle [3237c14](https://github.com/anthropics/rattle/commit/3237c1496bb7566637d2bacf51c67d8c984d4e56) (17 December 2026).

[Performance](#performance) · [Features](#features) · [Use cases](#use-cases) · [Ecosystem](#ecosystem)

## Performance

AMD Ryzen 9 9900X (12 cores), 62 GB of memory, Ubuntu 26.04

Release builds after a one-line change depend on the machine: Rattle is fastest here, Blood is fastest on a slower one with 2 CPU threads ([GitHub run](https://github.com/thisismydesign/rattle-blood-rust/actions/runs/52796030765)).

<!-- results -->
<table>
<tr><th align="left"><h3>Web server (requests per second)</h3></th><th align="right">Rust</th><th align="right">Blood</th><th align="right">Rattle</th></tr>
<tr><td>Get one product</td><td align="right">170k</td><td align="right">197k</td><td align="right">194k</td></tr>
<tr><td>List 100 products</td><td align="right">51k</td><td align="right">90k</td><td align="right">60k</td></tr>
<tr><td>Place an order</td><td align="right">154k</td><td align="right">197k</td><td align="right">185k</td></tr>
<tr><td>List 20 from Postgres, one user</td><td align="right">24k</td><td align="right">34k</td><td align="right">25k</td></tr>
<tr><th align="left"><h3>Everyday jobs (time)</h3></th><th align="right">Rust</th><th align="right">Blood</th><th align="right">Rattle</th></tr>
<tr><td>Summarize 200 MB of server logs</td><td align="right">167 ms</td><td align="right">78 ms</td><td align="right">83 ms</td></tr>
<tr><td>The same on 8 threads</td><td align="right">84 ms</td><td align="right">42 ms</td><td align="right">51 ms</td></tr>
<tr><td>Sort a CSV of 500,000 orders</td><td align="right">374 ms</td><td align="right">327 ms</td><td align="right">174 ms</td></tr>
<tr><td>Update a 19 MB JSON file</td><td align="right">42 ms</td><td align="right">29 ms</td><td align="right">70 ms</td></tr>
<tr><td>Search 5,000 files for a word</td><td align="right">32 ms</td><td align="right">29 ms</td><td align="right">38 ms</td></tr>
<tr><td>Shrink a 24-megapixel photo</td><td align="right">151 ms</td><td align="right">155 ms</td><td align="right">132 ms</td></tr>
<tr><td>Start and exit</td><td align="right">0.4 ms</td><td align="right">0.36 ms</td><td align="right">0.17 ms</td></tr>
<tr><th align="left"><h3>Memory used</h3></th><th align="right">Rust</th><th align="right">Blood</th><th align="right">Rattle</th></tr>
<tr><td>Web server</td><td align="right">6.0 MB</td><td align="right">4.3 MB</td><td align="right">1.4 MB</td></tr>
<tr><td>Summarize 200 MB of server logs</td><td align="right">59 MB</td><td align="right">56 MB</td><td align="right">31 MB</td></tr>
<tr><td>Sort a CSV of 500,000 orders</td><td align="right">150 MB</td><td align="right">98 MB</td><td align="right">136 MB</td></tr>
<tr><td>Update a 19 MB JSON file</td><td align="right">68 MB</td><td align="right">61 MB</td><td align="right">111 MB</td></tr>
<tr><td>Shrink a 24-megapixel photo</td><td align="right">213 MB</td><td align="right">140 MB</td><td align="right">211 MB</td></tr>
<tr><th align="left"><h3>Program size</h3></th><th align="right">Rust</th><th align="right">Blood</th><th align="right">Rattle</th></tr>
<tr><td>Web server</td><td align="right">2.8 MB</td><td align="right">2.1 MB</td><td align="right">0.98 MB</td></tr>
<tr><td>Everyday jobs</td><td align="right">0.57 MB</td><td align="right">0.61 MB</td><td align="right">0.39 MB</td></tr>
<tr><th align="left"><h3>Build the web server</h3></th><th align="right">Rust</th><th align="right">Blood</th><th align="right">Rattle</th></tr>
<tr><td>Dev, from scratch</td><td align="right">6.7 s</td><td align="right">2.1 s</td><td align="right">73 ms</td></tr>
<tr><td>Dev, one line changed</td><td align="right">201 ms</td><td align="right">281 ms</td><td align="right">74 ms</td></tr>
<tr><td>Release, from scratch</td><td align="right">9.4 s</td><td align="right">3.7 s</td><td align="right">329 ms</td></tr>
<tr><td>Release, one line changed</td><td align="right">1.2 s</td><td align="right">426 ms</td><td align="right">329 ms</td></tr>
<tr><th align="left"><h3>15,000-line project (one line changed)</h3></th><th align="right">Rust</th><th align="right">Blood</th><th align="right">Rattle</th></tr>
<tr><td>Check for errors</td><td align="right">83 ms</td><td align="right">37 ms</td><td align="right">–</td></tr>
<tr><td>Dev build</td><td align="right">132 ms</td><td align="right">183 ms</td><td align="right">20 ms</td></tr>
<tr><td>Release build</td><td align="right">558 ms</td><td align="right">339 ms</td><td align="right">116 ms</td></tr>
<tr><td>Build and run tests</td><td align="right">131 ms</td><td align="right">28 ms</td><td align="right">258 ms</td></tr>
<tr><td>Dev build with proofs</td><td align="right">–</td><td align="right">–</td><td align="right">5.9 s</td></tr>
<tr><td>Compiler memory</td><td align="right">192 MB</td><td align="right">285 MB</td><td align="right">83 MB</td></tr>
<tr><td>Compiler memory with proofs</td><td align="right">–</td><td align="right">–</td><td align="right">1,648 MB</td></tr>
<tr><th align="left"><h3>145,000-line project (one line changed)</h3></th><th align="right">Rust</th><th align="right">Blood</th><th align="right">Rattle</th></tr>
<tr><td>Check for errors</td><td align="right">795 ms</td><td align="right">60 ms</td><td align="right">–</td></tr>
<tr><td>Dev build</td><td align="right">1.1 s</td><td align="right">466 ms</td><td align="right">137 ms</td></tr>
<tr><td>Release build</td><td align="right">4.3 s</td><td align="right">639 ms</td><td align="right">466 ms</td></tr>
<tr><td>Build and run tests</td><td align="right">1.2 s</td><td align="right">55 ms</td><td align="right">2.4 s</td></tr>
<tr><td>Dev build with proofs</td><td align="right">–</td><td align="right">–</td><td align="right">49 s</td></tr>
<tr><td>Compiler memory</td><td align="right">763 MB</td><td align="right">749 MB</td><td align="right">294 MB</td></tr>
<tr><td>Compiler memory with proofs</td><td align="right">–</td><td align="right">–</td><td align="right">8,418 MB</td></tr>
</table>
<!-- /results -->

Release builds, unless it says dev. Rattle is without proofs, unless it says with proofs. [How it's measured](benchmarks/README.md). The same benchmarks also [run on GitHub](https://github.com/thisismydesign/rattle-blood-rust/actions/workflows/benchmarks.yml).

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
| Async or structured concurrency | ✅ | ✅ | ✅ |
| Macros | ✅ | 🟡 `@derive` only | 🟡 no procedural macros |
| Can use C libraries | ✅ | ✅ | 🟡 not covered by proofs |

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
| Libraries from the maintainers | Standard library | Standard library and [about 90 packages](https://github.com/anomalyco/blood/tree/dev/pkg) | Standard library and about 70 crates each from [Open Rattle][rattle-stack] and [Rattle Foundation](https://github.com/rattle-foundation/rattle/tree/main/stack) |
| Package index | [crates.io](https://crates.io): 430,000 | None official. Community: [bloodpkg](https://bloodpkg.com) | [Open Rattle](https://crates.openrattle.org): 6. Rattle Foundation: [planned](https://github.com/rattle-foundation/rattle/issues/28). Community: [Maraca](https://maraca.dev), 3,500 |
| GitHub stars | 123k | 27k | 34k |
| Licence | MIT or Apache 2.0 | MIT | Apache 2.0 |

[rattle-stack]: https://github.com/openrattleorg/rattle/tree/main/stack
