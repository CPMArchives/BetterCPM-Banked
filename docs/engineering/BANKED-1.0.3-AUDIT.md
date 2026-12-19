# BetterCP/M Banked 1.0.3 distribution audit

The final cpmsim release contains 23 images across nine sizes. All nine BASIC ABI2 8000h sets passed 361 console checks in aggregate. These cover A0 startup, named directories, disk access and capacity, CONFIG persistence, batch input, HELP, NOAH, FDB and its viewer, recovery verification, minimal boot and a 63,488-byte transient on a disposable work disk. The images rebuilt from the extracted source match byte for byte. See tools/check_banked_floppies.py and Qualification.txt inside the release kit.

The browser uses the final 800 KiB A disk. tools/check_live.js ran on the BetterJOUR/NAL core through startup, command dispatch, paging, named directories, help topics, overlays, batch input, file copying and halt. Earlier RC1 results below apply only to the legacy layout. The final floppy build has no new physical BIOS qualification.

## Historical RC1 distribution audit

The test target is the cpmsim distribution. The installed B volume uses
the existing MMI008 geometry with 128 directory entries and 2 KiB blocks.
The boot image is still on physical unit 0. Guest A and P occupy distinct
slices of unit 15. Install complete sets in new folders.

## Disk and command checks

- [Directory inventory](evidence/banked-1.0.3/layout.json) checks B, C and D against
  explicit file lists on all eight profiles and checks that every byte of
  E through P has the erased value. B0 has 47 guest utilities, six Banked
  commands and three support files. B31 contains only STARTUP.SUB.
- [Binary comparison](evidence/banked-1.0.3/binaries.json) reads each of the
  47 guest utilities back from B0. Of the 48 Standard distribution commands,
  23 remain byte-identical, 24 are adapted and SYSGEN runs offline. FDB
  now selects B0 for the implicit catalogue and internal viewer. NOAH opens
  its matching overlay there. HELP opens the local library or C0:HELP.LBR.
- [Guest exercises](evidence/banked-1.0.3/utilities.json) run 224 exchanges
  per profile. They cover HELP STAT from B31, B1 (LAB) and H0, FDB details
  after a user change, NOAH archive creation from H0, D0:ASK.SUB and both
  continuation and cancellation of STAT paging. BASIC output is compared
  across the page break. The 62 KiB COM and RSX test fixtures are added to
  temporary media before boot. The original images remain untouched.
- [Command queries](evidence/banked-1.0.3/cli.json) retain the Standard 1.4.1
  and Banked 1.0.1 CLI baselines used to diagnose the original command issues.
- [Startup](evidence/banked-1.0.3/startup.json) runs four cold starts per
  profile to check cancellation, configuration persistence and restoration.
  [Recovery](evidence/banked-1.0.3/recovery.json) covers minimal startup,
  restart, installation damage and offline snapshots.

## Compatibility

[Transfer guards](evidence/banked-1.0.3/guard.json) and
[media tests](evidence/banked-1.0.3/media.json) use disposable copies of
the new images. The [independent comparison](evidence/banked-1.0.3/compat.json)
rebuilds separate CCS test disks from the 1.0.2 and candidate source kits.
Both pass 239 safe cases at each split. The controlled BIOS run with P
absent passes 9 of 15 on each. Cases 0433, 0449, 0453, 0454, 0456 and
0458 remain open. The CCS comparison does not exercise the shipped B geometry.

## Reproduction

From the project checkout, run the following with the extracted kit and
the patched cpmsim executable. Tests use cpmtools and z80asm.

    python3 -B tools/check_banked_distribution.py "$kit"
    python3 -B tools/check_standard_binaries.py "$kit"
    python3 -B tools/check_banked_utilities.py "$kit" "$sim"
    python3 -B tools/check_banked_startup.py "$kit" "$sim"
    python3 -B tools/check_banked_kit_recovery.py "$kit" "$sim"
    python3 -B tools/check_banked_rc2_guard.py --images "$kit/factory" --simulator "$sim"
    python3 -B tools/check_banked_rc1.py --images "$kit/factory" --simulator "$sim"
    python3 -B tools/compare_banked_kits.py "$previous" "$kit" "$suite" "$sim"

To exercise the Journal core, load website/live/journal.js and
tools/check_banked_103_live.js with a fresh array named disks of the sixteen
BASIC ABI2 8000h physical disk images as Uint8Arrays in drive order.
This checks the guest program output. It does not certify the browser UI,
physical terminals, every command option or other platforms.
