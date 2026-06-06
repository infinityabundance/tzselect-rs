#!/usr/bin/env bash
# LEAPSELECT... TZSELECT-RS.1 oracle comparison.
# Drive BOTH the upstream tzselect.ksh (under bash) and tzselect-rs with the same
# scripted stdin + LC_ALL=C.UTF-8 COLUMNS=1 + the same TZDIR, capture stderr+stdout,
# normalize the two live-clock lines, and diff. Exit non-zero on any mismatch.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
KSH=$ROOT/lab/admit/tzdb-2026b/tzselect.ksh
ZD=$ROOT/lab/oracle/tzdir
RS=$ROOT/target/release/tzselect-rs
PASS=0; FAIL=0; FAILED_CASES=""

# Normalize: time-dependent lines, the build-baked version string, and $0 (the
# oracle's $0 is the script path; rs uses "tzselect").
norm() {
  sed -E \
    -e "s|$KSH|tzselect|g" \
    -e 's/^(Selected time is now:).*/\1 <CLOCK>/' \
    -e 's/^(Universal Time is now:).*/\1 <CLOCK>/' \
    -e 's/^(The system says Universal Time is).*/\1 <CLOCK>/' \
    -e 's/^tzselect \(tzcode\) .*/tzselect (tzcode) <VER>/'
}

# one <label> <stdin-bytes> [args...]
one() {
  local label=$1 input=$2; shift 2
  local oerr orc rerr rrc
  oerr=$(printf '%b' "$input" | LC_ALL=C.UTF-8 COLUMNS=1 TZDIR="$ZD" bash "$KSH" "$@" 2>&1 1>/tmp/o_out); orc=$?
  rerr=$(printf '%b' "$input" | LC_ALL=C.UTF-8 COLUMNS=1 TZDIR="$ZD" "$RS" "$@" 2>&1 1>/tmp/r_out); rrc=$?
  local od rd oout rout
  od=$(printf '%s' "$oerr" | norm); rd=$(printf '%s' "$rerr" | norm)
  oout=$(norm < /tmp/o_out); rout=$(norm < /tmp/r_out)
  if [ "$od" = "$rd" ] && [ "$oout" = "$rout" ] && [ "$orc" = "$rrc" ]; then
    PASS=$((PASS+1)); # echo "ok: $label"
  else
    FAIL=$((FAIL+1)); FAILED_CASES="$FAILED_CASES $label"
    echo "FAIL: $label  (oracle rc=$orc rs rc=$rrc)"
    if [ "${VERBOSE:-0}" = 1 ]; then
      echo "--- stderr diff (oracle<  rs>) ---"; diff <(printf '%s' "$od") <(printf '%s' "$rd") | head -30
      echo "--- stdout diff ---"; diff /tmp/o_out /tmp/r_out | head -6
    fi
  fi
}

# ---- the case matrix ----
one "version"            ""                 --version
one "help"               ""                 --help
one "unknown-long"       ""                 --bogus
one "extra-arg"          ""                 some-arg
one "eof-at-continent"   ""
one "bad-then-good"      '99\n8\n3\n1\n'
one "empty-then-good"    '\n8\n3\n1\n'
one "nonnum-then-good"   'xyz\n8\n3\n1\n'
one "europe-andorra-yes" '8\n3\n1\n'
one "europe-andorra-no-then-yes" '8\n3\n2\n8\n3\n1\n'
one "americas-us-eastern" '2\n49\n1\n1\n'
one "asia-eof-midcountry" '5\n'
one "africa-first-country" '1\n1\n1\n'
one "europe-britain" '8\n8\n1\n'
one "tz-string-valid"    '12\nAEST-10\n1\n'
one "tz-string-retry"    '12\nnonsense!!\nEST5EDT,M3.2.0,M11.1.0\n1\n'
one "coord-paris"        '11\n+4852+00220\n1\n1\n'
one "coord-flag"         '1\n1\n' -c +4852+00220
one "coord-buenosaires"  '11\n-3458-05831\n1\n1\n'

echo "=========================="
echo "PASS=$PASS FAIL=$FAIL"
[ -n "$FAILED_CASES" ] && echo "failed:$FAILED_CASES"
[ "$FAIL" = 0 ]
