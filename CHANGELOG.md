# Changelog

## 0.1.0

Initial release. Faithful Rust port of upstream `tzselect.ksh` (tzdb).

- Interactive timezone selector: continent → country → region, `-c` coordinates,
  proleptic POSIX `TZ` string, and `time`/`now` current-local-time paths.
- Native Rust ports of the embedded POSIX-awk programs (country/region/`TZ`
  derivation, great-circle distance ranking) and a hand-parsed POSIX-`TZ`
  grammar — **zero runtime dependencies**.
- Byte-identical prompt/output parity vs the driven `tzselect.ksh` oracle across
  all 525 continent/country/region leaf paths and a 1402-case differential sweep;
  time-dependent and read-EOF-hang paths classified.
- Kani proof of the menu-index guard; `cargo fuzz` targets for the driver and the
  POSIX-`TZ` validator.
- `#![forbid(unsafe_code)]`; `overflow-checks` in release.
