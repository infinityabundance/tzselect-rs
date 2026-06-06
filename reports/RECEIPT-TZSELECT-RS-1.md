# RECEIPT — TZSELECT-RS.1

**Goal.** Port upstream `tzselect.ksh` (IANA tzdb interactive timezone selector)
to memory-safe Rust, oracle-first: prompt/output-sequence parity vs the upstream
shell oracle on representative + exhaustive scripted paths, with classified
time-dependent surfaces, Kani, and fuzz.

**Result.** ✅ Complete. `tzselect-rs 0.1.0` reproduces the driven `tzselect.ksh`
oracle **byte-for-byte** (stderr + stdout + exit) across **all 525** continent →
country → region leaf paths and a **1402-case** differential sweep (0 failures);
the menu-index guard is Kani-proven; the driver and POSIX-`TZ` validator are
fuzz-clean. Zero runtime dependencies; `#![forbid(unsafe_code)]`.

## Method (oracle-first)

1. **Admit** the pinned tzdb-2026b bundle (`ffad46a0…`, OpenPGP GOODSIG, Paul
   Eggert); extract `tzselect.ksh` (`18a20b55…`, 801 lines), `tzselect.8`,
   `iso3166.tab`, `zone1970.tab`, `zonenow.tab`. See `reports/admission/`.
2. **Read** the whole script + the Makefile `tzselect:` rule (shebang
   `#!/bin/bash`, `KSHELL=/bin/bash`, substitutes `AWK`/`PKGVERSION`/`TZDIR`/
   `TZVERSION`). The oracle runs under bash — no ksh needed.
3. **Establish a deterministic oracle:** `LC_ALL=C.UTF-8 COLUMNS=1 TZDIR=<tree>
   bash tzselect.ksh`. `COLUMNS=1` forces single-column `select` (matching the
   script's own portable `doselect`); `C.UTF-8` makes names raw-UTF-8
   (`translit=false`, no `iconv`) and the sort bytewise — both Rust-reproducible.
4. **Port** to native Rust (`src/lib.rs` + `src/logic.rs`) with script line
   citations: arg parsing; table reads; the `select`/`doselect` loop; the
   continent extraction; `output_country_list`; region/`tz` derivation; the
   coordinate great-circle distance ranking (`%g` + `sort -n`); the POSIX-`TZ`
   grammar (hand-parsed, no regex crate); the `time`/`now` time-table; the
   confirmation summary + Yes/No; the final `say "$tz"`.
5. **Verify** byte parity via the oracle sweep (`reports/oracle/`).
6. **Kani** (`reports/kani/`) + **fuzz** (`reports/fuzz/`).

## Subtle bytes diagnosed (not guessed)

- **bash `select` writes `\n` to STDOUT on EOF** (the menu/prompt go to stderr).
  Found by a differential sweep that compared *raw* stdout bytes; a `$(...)`-based
  comparison had masked it (command substitution strips trailing newlines).
- **No-sign coordinates:** awk's `match(coord, /..*[-+]/)` fails → latitude
  `substr(,1,-2)=""` (→0), longitude `substr(,-1)`=the whole string.
- **`read tz` EOF:** the upstream `while …; read tz; …` loop has no `|| exit`, so
  it **infinite-loops** on EOF; tzselect-rs exits cleanly (classified divergence).

## Gate

`cargo test` 11 passed · `cargo fmt --check` clean · `cargo clippy --all-targets
-- -D warnings` clean · `cargo kani` verified · release builds with
`overflow-checks = true`.

## Non-claims

tzselect-rs does not define timezone policy or choose a timezone for the user.
Byte parity is scoped to the deterministic `LC_ALL=C.UTF-8 COLUMNS=1` oracle; the
live-clock `time`/`now` menus, the upstream EOF infinite-loop, wide-terminal
multi-column `select` layout, and non-UTF-8 `iconv` transliteration are
classified. No libc `localtime`/`strftime` runtime scope.
