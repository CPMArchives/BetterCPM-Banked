# BetterCP/M Banked 1.1 RC2 qualification

23 December 2026. Local candidate built on macOS from the working tree.
The previous working disks remain separate. This is an emulator test
record. Physical RC2014 hardware and final release approval remain open.

## Changes since RC1

- HELP MOUNT and HELP DUP keep commands on separate lines. DUP explains
  creation on the current platform. The Mac launcher creates IBM 3740
  images. RomWBW DUP creates images on a FAT host.
- MOUNT collapses extra spaces between tokens. DIR reports NO DISK MOUNTED
  for an empty image drive and INVALID DRIVE for an unassigned letter.
- CONFIG /SHOW appends R/O or R/W to mounted image names.
- Start.command defaults to read-only host images. The --write option
  grants access to one existing image. The --create option creates one
  256,256-byte blank image exclusively. Both options take a short filename
  in the selected profile. MOUNT /RO always takes precedence.
- REN.COM accepts a matching drive on both operands, including the
  source-first form. A drive on the destination alone supplies the drive
  for a bare source. REN checks the resolved drive and current user before
  changing any directory entry. HELP REN gives examples.
- REN and ERA use singular counts for a single file. Both utilities
  are built from the current A-P sources instead of the seed disk.
- The startup banner identifies the boot drive without the BASIC label.

## Reproduction

Use the prerequisites and external fixtures in the [RC1 test notes](BANKED-1.1-RC1.md).
From the repository root, choose a fresh output directory for each build.

```sh
python3 -B tools/build_banked_candidate.py "$Z80PACK" build/1.1-rc2
python3 -B tools/check_banked_candidate.py build/1.1-rc2
python3 -B tools/check_banked_rc2.py build/1.1-rc2
```

The launcher tests use disposable extracted copies. They check creation,
reopening, refusal to replace existing images, rejection of paths, a
read-only remount, drive status, file contents, renaming and erasure.
An early test found that a rejected cross-drive REN could still mutate
the directory. The final build returns the error to the top-level
parser before any file operation. The regression test renames the
unchanged source after the rejected command.

## Results

- SHA-256 manifests and extracted package contents passed. Both cpmsim
  profiles passed the launcher checks, including access to HELP from A0
  and M0. The library has 67 topics for cpmsim and 68 for RomWBW.
- The RC2 regression tests passed on both cpmsim profiles. Separate REN
  tests passed for core selection, workflow, failure handling, protection
  and collisions.
- The public BIOS probe, RSX load and removal, CPX listing, CONFIG,
  maximum-size COM and oversize rejection passed on both TPA profiles
  on cpmsim and emulated RomWBW.
- The standalone image ran on an emulated RC2014 with RomWBW 3.6.0.
  Both profiles reported empty K: correctly, mounted SIGMV104.DSK
  with extra spaces, displayed R/W, listed the catalog and dismounted.
- Both HD512 and HD1K Combo images passed native drive assignment,
  saved configuration, reboot into 62K, and write isolation checks.

## DUP formatting on cpmsim

Both 63K and 62K passed on fresh extractions of the RC2 ZIP with
disposable IBM 3740 images and RAM256 disks. No installed disk was used.

- Cancelling either floppy format kept the entire image byte-identical.
  BIG.COM still ran after each cancellation.
- Quick format cleared only the 16 skewed 128-byte directory records.
  Full format produced E5h throughout all 256,256 bytes, including the
  final partial host sector. Both passed DUP /VERIFY, showed 241K free
  after remount, and ran a freshly copied BIG.COM.
- Both modes refused the boot disk on A: and after reassignment to C:,
  the current floppy drive, and a read-only mount. Byte comparisons
  confirmed the system and floppy images were unchanged by each refusal.
- On M:, cancelling either format preserved a runnable BIG.COM.
  Completing each format restored 248K free and passed DUP /VERIFY.

The comprehensive memory utilization audit is deferred until after 1.1.
