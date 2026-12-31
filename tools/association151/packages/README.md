# 1.5.1 package qualification

These scripts preserve the ordinary functional recipes used for candidate
source 15025239. They write disposable disk copies only, never real devices.
Use assertions, the qualified Z80 assembler/cpmtools, and Python 3. Browser tests
also require Playwright 1.60.0 with its matching headless Chromium installed in a
task-local directory. Block all browser HTTP requests, as the recipe does.

Pass a qualification workspace as the single argument. Its input layout is:

- `candidate-15025239/`: the six archives, external SHA256SUMS and provenance;
- `unpacked-15025239/`: extracted candidate archives, preserving their prefixes;
- `previous-1.5/`: extracted published Slices and Slices-MMS 1.5 templates;
- `platform/`: official RomWBW 3.6.0 hd512_combo.img, hd1k_combo.img and diskdefs;
- `package-lab/`: those three files plus the qualified rc2014-usb executable and
  unchanged RCZ80_std.rom (symlinks to read-only inputs are sufficient).

Run from the repository root, using fresh output paths (the scripts retain the
campaign names from the recorded run). `browser.py` precedes `slices.py`; the
other scripts are independent. Run `launcher-extra.py` after `launcher.py`. `native.py` schedules four isolated processes,
covering both formats and editions, stock/62K/63K hosts and fresh/upgrade cases.
Only `--previous` upgrades use the published 1.5 slice as destination history.
`launcher.py` compiles the shipped runtime and SDK examples and checks a custom
reader under a fresh CHECK.CCP name; MINI.CCP is already shipped.

The coordinator's initial launcher attempts used an existing MINI filename and
then incorrect acknowledgement expectations. The final recipe uses the observed
and retained fixture strings `CCP active` and `Default CCP`; no guest correction
was needed. A standalone-header fixture was corrected to pass one slice to the
existing IDE-header helper. The sequential native run was interrupted in favor
of the isolated concurrent campaign; it is not a passing result.

Use the completed evidence report for exact outcomes and limitations. These
scripts do not grant release approval or perform central decision intake.

After all campaigns complete, run `check.py WORKSPACE` and then
`collect.py WORKSPACE FRESH_EVIDENCE_DEST`. Collection refuses incomplete campaigns,
checks retained bytes for local absolute paths, publishes a fresh evidence
directory only after complete collection, and retains JSON rows and a deterministic log archive, and records hashes of both
original logs and any copy with local workspace paths removed. Disk images and
build trees are excluded. Keep the unpublished six candidate ZIPs separately.

The recorded regression campaign began with the existing serial runner, then
resumed incomplete cases concurrently through `regress-resume.py WORKSPACE
RUNTIME AUX_RUNTIME`. Stop the serial runner first. Each fixture uses its own
temporary image. Completed cases retain their matching-image logs; an interrupted
case is rerun. The final gate verifies all 38 log markers and their embedded
source/provider image hashes against the corrected catalog.
