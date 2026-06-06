# RECEIPT — oracle differential sweep

**Harness:** `lab/oracle/sweep.py` (paths derived from the script location — no
absolute-path leak). Also `lab/oracle/compare.sh` (a hand-curated case list).

## What it tests

`tzselect.ksh` is interactive, so the oracle is a **driven shell process**: feed
the same scripted stdin to both `bash tzselect.ksh` and `tzselect-rs` under
`LC_ALL=C.UTF-8 COLUMNS=1` with a shared `TZDIR`, then compare normalized
stderr (prompts/menus) + stdout (the chosen `TZ`) + exit status.

Two surfaces are normalized/classified (never reproduced byte-for-byte):
- the live-clock lines `Selected time is now:` / `Universal Time is now:` and the
  interactive `time`/`now` local-time menus — **time-dependent**;
- the `read tz` EOF case — the upstream `while …; read tz; …` loop has no
  `|| exit` and **infinite-loops** on EOF; tzselect-rs exits cleanly.

## Method

1. **Exhaustive enumeration:** discover every continent → country → region menu
   size from the (fast) rs binary, then run *both* engines on each full leaf path
   (continent, country, region, Yes) and compare.
2. **Differential random sweep:** thousands of random scripted navigation
   sequences (menu numbers, empty/invalid input, coordinates, `TZ` strings, junk)
   — `time`/`now` and read-EOF-hang scripts auto-classified, the rest byte-compared.

## Result

| Metric | Value |
|--------|-------|
| Continent→country→region leaf paths | **525 / 525 byte-identical** |
| Differential random sweep (`sweep.py 1000`) | **PASS=1402 · FAIL=0** |
| — time-dependent classified | 85 |
| — read-EOF-hang classified | 38 |
| Re-confirmation (`sweep.py 250`, rebuilt binary) | **PASS=737 · FAIL=0** |

**0 failures.** Every deterministic path — menus, coordinate ranking,
POSIX-`TZ` validation, bad-input re-prompts, EOF — is byte-identical to the
upstream oracle.

## Bugs the sweep found (and the fixes)

- **stdout `\n` on EOF:** bash's `select` builtin writes a newline to stdout on
  EOF; tzselect-rs now does too (`doselect`). A `$(...)`-based comparison had
  masked it; the raw-byte sweep caught it.
- **No-sign coordinates** (e.g. `-c 14`): the latitude/longitude split must match
  awk's failed `match(/..*[-+]/)` → latitude `""`(→0), longitude the whole string.

## Reproduce

```
cargo build --release
zic -d lab/oracle/tzdir lab/admit/tzdb-2026b/tzdata.zi   # + copy the .tab files
python3 lab/oracle/sweep.py 1000
```
