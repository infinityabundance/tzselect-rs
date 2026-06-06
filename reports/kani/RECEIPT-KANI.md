# RECEIPT — Kani

**Tool:** `cargo-kani 0.67.0`.

**Harness:** `menu_index_guard_is_sound` (`src/lib.rs`, `#[cfg(kani)] mod kani_harness`).

## What it proves

`doselect` returns `items[n - 1]` only inside the guard `(1..=items.len())`. The
proof shows that guard implies `n >= 1` (so `n - 1` never underflows) and
`n - 1 < len` (so the index is in bounds) for any menu size up to 4096 — the
only index arithmetic in the interactive driver, hence no out-of-bounds panic.

A reduced-surface, pure-arithmetic invariant per the Kani doctrine: prove sharp
helper invariants, not broad parser vibes.

## Result

```
SUMMARY:
 ** 0 of 58 failed
VERIFICATION:- SUCCESSFUL
Verification Time: 0.07s
```

✅ **Verified — 0 failed, 0 counterexamples.**

## Reproduce

```
cargo kani --harness menu_index_guard_is_sound
```
