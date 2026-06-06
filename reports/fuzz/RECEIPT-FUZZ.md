# RECEIPT — fuzz

**Tool:** `cargo-fuzz 0.13.1` (libFuzzer + AddressSanitizer), Rust nightly.

**Targets** (`fuzz/fuzz_targets/`):
- `driver` → `tzselect_rs::fuzz::__fuzz_run` — drives the full interactive `run`
  over arbitrary scripted input + arbitrary `iso3166`/`zone1970` tables.
- `posix_tz` → `tzselect_rs::fuzz::__fuzz_posix_tz` — the hand-written POSIX
  proleptic-`TZ` grammar validator.

**Crate detachment:** `fuzz/Cargo.toml` declares an empty `[workspace]`, so the
fuzz crate is its own workspace root and the parent `tzselect-rs` gate
(`build`/`test`/`clippy`/`fmt`) never compiles it — verified.

## What it stresses

The whole menu driver (no OOB menu index, no slice-on-non-char-boundary in the
table/awk-port code, no arithmetic overflow in the coordinate geometry or the
time-table) and the POSIX-`TZ` matcher (must never panic on any bytes).

## Result

```
posix_tz: Done 31347380 runs in 41 seconds   — 0 crashes
driver:   Done   574304 runs in 41 seconds   — 0 crashes
```

✅ **0 crashes / 0 panics.** Bounded clean runs, not saturation; a longer
campaign is an operator step.

## Reproduce

```
cargo +nightly fuzz run posix_tz -- -max_total_time=40
cargo +nightly fuzz run driver   -- -max_total_time=40
```
