#![no_main]
//! Fuzz the hand-written POSIX proleptic-`TZ` grammar validator (the awk
//! `check_POSIX_TZ_string` regex equivalent). Must never panic on any bytes.
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    let s = String::from_utf8_lossy(data);
    tzselect_rs::fuzz::__fuzz_posix_tz(&s);
});
