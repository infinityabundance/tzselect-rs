#![no_main]
//! Drive the full interactive `run` over arbitrary scripted input + arbitrary
//! `iso3166`/`zone1970` tables. The selector must never panic — no OOB menu
//! index, no slice-on-non-char-boundary, no arithmetic overflow in the coord
//! geometry or the date decomposition.
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    let s = String::from_utf8_lossy(data);
    // Split the blob into input / iso3166 / zone1970 on a rare sentinel so one
    // corpus entry exercises both the navigation and the table parsing.
    let mut parts = s.splitn(3, '\u{1}');
    let input = parts.next().unwrap_or("");
    let iso = parts.next().unwrap_or("AD\tAndorra\nUS\tUnited States\n");
    let zone = parts
        .next()
        .unwrap_or("AD\t+4230+00131\tEurope/Andorra\nUS\t+404251-0740023\tAmerica/New_York\tEastern\n");
    tzselect_rs::fuzz::__fuzz_run(input, iso, zone);
});
