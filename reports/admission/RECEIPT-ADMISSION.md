# RECEIPT — admission (tzdb-2026b)

The pinned upstream reference for TZSELECT-RS.1.

| Artifact | sha256 |
|----------|--------|
| `tzdb-2026b.tar.lz` (bundle) | `ffad46a04c8d1624197056630af475a35f3556d0887f028ac1bd33b7d47dc653` |
| `tzselect.ksh` (801 lines) | `18a20b559db50b2c84c75ece7dbcf00e2ff2f98805cf1bdd77fc341434689de9` |
| `tzselect.8` (man page) | `a1325f57dc3a0809d03b3846d3d7c1fc42a62c92de9639cff38307392779d8c1` |
| `zone1970.tab` | `406555546e685b34eb46c24d826b649dd35e9d202f4c13a3c621ff21eddc1583` |
| `iso3166.tab` | `837c80785080c8433fd9d4ea87e78f161ac7a40389301c5153d4f90198baeb2a` |

- **Signature:** the bundle's detached OpenPGP signature verifies **GOODSIG /
  VALIDSIG** under the published tz key fingerprint
  `7E37 92A9 D8AC F7D6 33BC 1588 ED97 E90E 62AA 7E34` ("Paul Eggert").
- **Build model** (`Makefile`): `tzselect:` substitutes `#!/bin/bash → #!$(KSHELL)`
  (`KSHELL=/bin/bash`), `AWK=awk`, `PKGVERSION='($(PACKAGE)) '` (`PACKAGE=tzcode`
  → `(tzcode) `), `REPORT_BUGS_TO`, `TZDIR`, `TZVERSION` (→ `2026b`). So the
  distributed `--version` reads `tzselect (tzcode) 2026b`.
- **Oracle environment:** `zic -d <TZDIR> tzdata.zi` builds the compiled-zone
  tree; the `.tab` files are copied alongside. The bundle/extracted set is
  **pinned by hash, never vendored** (gitignored); re-fetchable from
  `https://data.iana.org/time-zones/releases/tzdb-2026b.tar.lz`.
