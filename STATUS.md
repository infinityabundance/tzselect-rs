# STATUS — tzselect-rs

**Campaign:** TZSELECT-RS.1 — port upstream `tzselect.ksh` (tzdb interactive
timezone selector) to memory-safe Rust, oracle-first.

**State:** ✅ complete. Byte-identical prompt/output parity vs the driven
`tzselect.ksh` oracle across all 525 menu leaf paths + a 1402-case differential
sweep; time-dependent and read-EOF-hang paths classified; Kani-proven; fuzz-clean.

## Evidence ledger

| Axis | Result |
|------|--------|
| Continent→country→region leaf paths (exhaustive) | **525 / 525 byte-identical** |
| Differential random sweep | **1402 PASS · 0 FAIL** |
| — time-dependent (`time`/`now` live-clock menus) | 85 classified |
| — `read tz` EOF (upstream infinite-loops; rs exits) | 38 classified |
| `--help` / `--version` / arg-errors | exact |
| Coord (`-c` / menu), POSIX-`TZ` string, bad-input re-prompts, EOF | match |
| Kani | `menu_index_guard_is_sound` verified (0/58 failed) |
| Fuzz | `posix_tz` 31M execs · `driver` 574k execs · 0 crashes |
| Tests | 11 (`cargo test`: 10 golden + posix_tz) |
| `fmt` / `clippy -D warnings` | clean |
| Runtime dependencies | 0 |
| `unsafe` | forbidden (`#![forbid(unsafe_code)]`) |

## Parity discipline

The oracle is the **driven shell** `LC_ALL=C.UTF-8 COLUMNS=1 bash tzselect.ksh`
(single-column `select`, raw-UTF-8 names, bytewise sort). tzselect-rs reproduces
its stderr (prompts/menus), stdout (the `TZ`), and exit status byte-for-byte.

**The subtle bytes that took finding:**
- bash's `select` builtin writes a `\n` to **stdout** on EOF (the menu goes to
  stderr) — tzselect-rs emits it too.
- `$(...)` strips trailing newlines (masks differences); the Python sweep
  compares raw bytes so it does not.
- no-sign coordinates: awk's `match(/..*[-+]/)` fails → latitude `""`(→0),
  longitude the whole string.

## Pinned admission (tzdb-2026b)

| File | sha256 |
|------|--------|
| `tzselect.ksh` (801 lines) | `18a20b559db50b2c84c75ece7dbcf00e2ff2f98805cf1bdd77fc341434689de9` |
| `zone1970.tab` | `406555546e685b34eb46c24d826b649dd35e9d202f4c13a3c621ff21eddc1583` |
| `iso3166.tab` | `837c80785080c8433fd9d4ea87e78f161ac7a40389301c5153d4f90198baeb2a` |
| bundle `tzdb-2026b.tar.lz` | `ffad46a04c8d1624197056630af475a35f3556d0887f028ac1bd33b7d47dc653` (GOODSIG, Paul Eggert) |

## Non-claims

- Not a timezone authority; does not choose a zone for the user.
- Byte parity is scoped to the deterministic `LC_ALL=C.UTF-8 COLUMNS=1` oracle;
  live-clock menus, the upstream EOF infinite-loop, wide-terminal multi-column
  layout, and non-UTF-8 `iconv` transliteration are classified, not reproduced.
- No libc `localtime`/`strftime` runtime scope.
