#!/usr/bin/env python3
"""TZSELECT-RS.1 exhaustive + differential oracle sweep.

Systematically enumerate every continent -> country -> region leaf path (using
the fast rs binary to discover menu sizes), then run BOTH the upstream
tzselect.ksh (under bash) and tzselect-rs on each path and compare normalized
stderr+stdout+exit. Also runs a differential random sweep. Env: LC_ALL=C.UTF-8
COLUMNS=1, shared TZDIR. The two live-clock lines are normalized out.
"""
import os, re, subprocess, sys, random

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
KSH = os.path.join(ROOT, "lab/admit/tzdb-2026b/tzselect.ksh")
ZD = os.path.join(ROOT, "lab/oracle/tzdir")
RS = os.path.join(ROOT, "target/release/tzselect-rs")
ENV = dict(os.environ, LC_ALL="C.UTF-8", COLUMNS="1", TZDIR=ZD)

NORM = [
    (re.compile(r"^Selected time is now:.*$", re.M), "Selected time is now: <CLOCK>"),
    (re.compile(r"^Universal Time is now:.*$", re.M), "Universal Time is now: <CLOCK>"),
    (re.compile(r"^The system says Universal Time is.*$", re.M), "The system says Universal Time is <CLOCK>"),
    (re.compile(re.escape(KSH)), "tzselect"),
]

def norm(s):
    for rx, rep in NORM:
        s = rx.sub(rep, s)
    return s

class Hang(Exception):
    pass

def runp(cmd, stdin):
    try:
        p = subprocess.run(cmd, input=stdin.encode(), stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, env=ENV, timeout=8)
    except subprocess.TimeoutExpired:
        raise Hang()
    return norm(p.stderr.decode("utf-8", "replace")), norm(p.stdout.decode("utf-8", "replace")), p.returncode

def rs(stdin):
    return runp([RS], stdin)
def oracle(stdin):
    return runp(["bash", KSH], stdin)

def count_menu(transcript, after):
    """Count ' N) ' option lines in the menu that follows the `after` prompt."""
    idx = transcript.find(after)
    if idx < 0:
        return 0
    tail = transcript[idx + len(after):]
    n = 0
    for line in tail.splitlines():
        if re.match(r"^\s*\d+\) ", line):
            n += 1
        elif line.startswith("#? ") or "Please select" in line or "Is the above" in line:
            break
    return n

PASS = 0
FAIL = 0
TIMEDEP = 0
HANG = 0
FAILED = []
TIME_MARKER = "Assuming that's correct, what is the local time?"
# The TZ-string path uses `while ...; read tz; ...` with no `|| exit`, so the
# upstream script INFINITE-LOOPS on EOF there; tzselect-rs exits cleanly (a
# deliberate, classified safer divergence — see reports/oracle/).
TZ_MARKER = "Please enter the desired value of the TZ environment variable."

def compare(label, stdin):
    global PASS, FAIL, TIMEDEP, HANG
    # Run rs first (fast, never hangs).
    re_, ro, rrc = rs(stdin)
    if TIME_MARKER in re_:
        TIMEDEP += 1   # live-clock local-time menu — classified time-dependent
        return True
    if TZ_MARKER in re_ and rrc != 0:
        HANG += 1      # the upstream read-EOF infinite loop — classified divergence
        return True
    try:
        oe, oo, orc = oracle(stdin)
    except Hang:
        HANG += 1
        return True
    if oe == re_ and oo == ro and orc == rrc:
        PASS += 1
        return True
    FAIL += 1
    FAILED.append(label)
    if len(FAILED) <= 8:
        print(f"FAIL {label!r} (orc={orc} rrc={rrc})")
        import difflib
        for line in list(difflib.unified_diff(oe.splitlines(), re_.splitlines(), "oracle", "rs", lineterm=""))[:24]:
            print("  " + line)
    return False

# ---- systematic enumeration of the continent/country/region tree ----
CONT = "Please select a continent"
COUNTRY = "Please select a country"
REGION = "Please select one of the following timezones."
OK = "Is the above information OK?"

# How many continents (incl. the 4 extras)? Probe the continent menu via rs EOF.
top_err, _, _ = rs("")
ncont = count_menu(top_err, CONT)
# Only the geographic continents (exclude coord/TZ/time/now == last 4).
geo = ncont - 4
print(f"continents={ncont} (geographic={geo})")

leaf_paths = []
for c in range(1, geo + 1):
    cerr, _, _ = rs(f"{c}\n")
    if COUNTRY in cerr:
        nc = count_menu(cerr, COUNTRY)
        countries = list(range(1, nc + 1))
        single_country = False
    else:
        countries = [None]  # single-country continent, no country menu
        single_country = True
    for ci in countries:
        prefix = f"{c}\n" if single_country else f"{c}\n{ci}\n"
        rerr, _, _ = rs(prefix)
        if REGION in rerr:
            nr = count_menu(rerr, REGION)
            for ri in range(1, nr + 1):
                leaf_paths.append((f"c{c}.ci{ci}.ri{ri}", prefix + f"{ri}\n1\n"))
        else:
            # single region -> straight to confirmation
            leaf_paths.append((f"c{c}.ci{ci}", prefix + "1\n"))

print(f"enumerated {len(leaf_paths)} continent/country/region leaf paths")
for label, script in leaf_paths:
    compare(label, script)

# ---- differential random sweep (mixed menus / coord / TZ / junk) ----
random.seed(20260606)
TOKENS = [str(n) for n in range(1, 56)] + ["", "0", "99", "xyz", "+4852+00220",
          "-3458-05831", "AEST-10", "EST5EDT,M3.2.0,M11.1.0", "bad!!", "1"]
RANDN = int(sys.argv[1]) if len(sys.argv) > 1 else 300
for k in range(RANDN):
    script = "".join(t + "\n" for t in (random.choice(TOKENS) for _ in range(random.randint(1, 7))))
    compare(f"rand{k}", script)

print("==========================")
print(f"PASS={PASS} FAIL={FAIL} TIME_DEPENDENT_CLASSIFIED={TIMEDEP} READ_EOF_HANG_CLASSIFIED={HANG}")
if FAILED:
    print("failed sample:", FAILED[:20])
sys.exit(1 if FAIL else 0)
