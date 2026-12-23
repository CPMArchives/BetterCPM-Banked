# Banked 1.1 candidate qualification

23 December 2026 • local builds • macOS • emulated RC2014 and cpmsim

## Build and verify

Use an empty output directory and a local z80pack Git checkout containing
the commit pinned in third_party/z80pack/upstream.json. The builder
extracts the pinned objects and checks the patch hashes. In addition to
the tools in the [slice guide](../user/INSTALL-SLICES.md), the combined
package needs a C compiler, make, unzip and macOS command line tools.

```sh
make romwbw
python3 -B tools/build_banked_candidate.py "$Z80PACK" build/1.1-rc1
python3 -B tools/check_banked_candidate.py build/1.1-rc1
```

The candidate builder reads the checkout, including local changes.
For publication rebuild from a reviewed, clean commit and keep its
corresponding source available with the three binary kits. The test
extracts each archive into temporary storage. It runs the packaged
launcher, checks HELP references and exercises both profiles. For
additional application tests extract the cpmsim ZIP separately, start
it once to compile the simulator and use EXIT. Set SIM to that extracted
directory. The launcher defaults to 63 KiB and keeps separate state for
each TPA. The linear z80pack profile uses file-backed AUX to avoid
requiring an external cpmrecv or sharing named pipes between sessions.

## Fixture setup

Use the disposable lab described in [the TPA notes](BANKED-TPA63.md).
LAB contains the generated Banked-USB.ide, an EmulatorKit rc2014-usb
executable with USB tracing, RCZ80_std.rom from RomWBW 3.6.0, and the
SIGM directory and Banked-USB.img developer test library. The latter
must contain SIGMV104.DSK and Z80HDB.DSK under /SIGM. For check_banked_tpa
also put a copy of the compiled linear cpmsim at LAB/cpmsim and the 63 KiB
factory image at LAB/disks/drivea.dsk. Use copies, never a working disk.
COMBO contains the same emulator and ROM plus the standard six-slice
hd1k_combo.img and hd512_combo.img from RomWBW 3.6.0. SLICES is the
extracted Slices folder. PREVIOUS contains earlier Banked slice images.
These test fixtures are separate from the public packages.

```sh
python3 -B tools/check_banked_profile_apps.py cpmsim "$SIM"
python3 -B tools/check_banked_profile_apps.py romwbw "$LAB"
python3 -B tools/check_banked_tpa.py "$LAB"
for test in fat12 fat16 fragments rom_fat; do
    python3 -B "tools/check_banked_$test.py" "$LAB" || exit 1
done
python3 -B tools/check_banked_boot_fat.py "$LAB" "$COMBO" --unit 2 --bits 32
for test in recovery interrupt copy; do
    python3 -B tools/check_banked_release.py "$LAB" "$test" --log "$test.txt" || exit 1
done
node tools/check_banked_combo.mjs "$COMBO" "$SLICES" "$OUT"
python3 -B tools/check_banked_combo_assign.py "$COMBO" "$SLICES" hd512
python3 -B tools/check_banked_combo_assign.py "$COMBO" "$SLICES" hd1k --fat32 "$LAB/Banked-USB.img"
for kind in hd1k hd512; do
    for host in stock 63; do
        python3 -B tools/check_banked_install.py "$COMBO" "$SLICES" "$kind" "$host" || exit 1
    done
    python3 -B tools/check_banked_install.py "$COMBO" "$SLICES" "$kind" 62 --upgrade || exit 1
    python3 -B tools/check_banked_install.py "$COMBO" "$SLICES" "$kind" stock --upgrade --previous "$PREVIOUS" || exit 1
done
```

Use a new OUT directory for the JavaScript test. Run copy timing alone.
With several emulators running, wall times include substantial host
contention. The timing test counts USB reads of the last directory
sector and compares the B: and C: copies independently with the D:
source using host extraction. The interruption test kills only its
own emulator while DUP is writing unused sectors on a scratch FAT12
volume. It does not claim atomicity during a metadata commit, a full
format or an in-place OS upgrade.

## Test image identities

| Input | SHA-256 |
| --- | --- |
| Official HD1K Combo | 0a74798b9b5c99883a7e66ac0f92916e3ddf131ae7c48428a53005da888a45b4 |
| Official HD512 Combo | f9a17434f969762d9dcb762d13777f0e48ce409da50a26cf13e4d251b26dd69c |
| FAT16 development HD1K | 2b2bb29b8fac94adcab81c65a04dc42e3f0723219ce7c2a9688522853f5518c2 |
| FAT16 development HD512 | e6177a25d6204deb8d4109c80c6fc0b1a2a55aeaab2d14f855622aac6e294b98 |

## Build scope

A disposable local clone included the pending changes on top of c2e85c4b.
The final make output matched both packaged slices, both installer pairs,
the standalone disk after stripping its emulator header and the memory
report. The 62 and 63 KiB limits are 63,488 and 64,512 bytes. Loader space
is tight. HD1K has 48 bytes free in its lower region, HD512 has 66 and
both have 45 in the upper region. Cold scan space is tracked separately.

The initial storage run used the same operating system with earlier
utility labels. Byte comparison of the HD512 slice and 63 KiB linear disk
found identical reserved areas. The only changed user files were CONFIG,
CPX, RSX and VER. The final cpmsim launcher also restores terminal input
after the embedded Python script and includes the local AUX change.

Physical RC2014 hardware, arbitrary third-party firmware, every CP/M
application and arbitrary power-loss points are outside these results.
No release upload, website change or live disk installation is part of
this check.

## Qualification results

- Rebuilt from a second isolated clone. All three ZIP hashes and the
  memory report matched. Both packaged cpmsim profiles booted, exited
  and restarted from the extracted launcher. The 47 utility HELP
  references resolved against 67 library entries on cpmsim and 68 on
  RomWBW. The launcher test opened referenced topics from A0 and M0 on
  cpmsim. HELP MOUNT was also opened under RomWBW.
- On all four platform and TPA combinations a transient followed the
  public BIOS jump table to SELDSK and read the A: DPB. Another test
  installed the SDK COUNTER provider, found TICK in RSX LIST and
  unloaded it. CPX LIST, CONFIG /SHOW, the maximum COM and oversized
  COM were exercised. This tests the fixed CPX profile. The final TPA
  suite verified cpmsim read-only 512 MiB access, RAM256, the complete
  final allocation block on RC2014, CONFIG persistence across 63/62/63
  KiB boots and a cold restart.
- Both stock Combo layouts booted with A: on slice 6. STARTUP.SUB
  mapped B: to MD0. ASSIGN, MD1 write rejection, SD and IDE mappings,
  save, alternate TPA boot and REBOOT were exercised. HD1K included
  a FAT.COM round trip on FAT32 with host comparison. The HD512
  mapping run preceded the label cleanup. The initial HD1K test under
  contention hit a 25-second prompt deadline during PIP. Repeating
  with a 150-second ceiling passed, including host byte comparison.
- On each layout stock RomWBW CP/M 2.2 performed a new installation
  with the final pair. The native installer also upgraded an earlier FAT16
  development slice from stock RomWBW CP/M 2.2. Banked 63 KiB performed
  a new install and 62 KiB performed an upgrade. A modified test slice
  included different startup bytes, reserved configuration data and
  user 9 PERSONAL.TXT. The test compared the resulting files, protected
  sectors and every byte outside the target slice and then booted it.
  The upgrade target was a Banked **RomWBW** slice. This does not test
  in-place conversion of a 1.0.x cpmsim floppy.
- Before the utility label cleanup the FAT12/16/32 runs covered
  fragmented media on both TPAs, packed FAT12 sector crossings, broken
  and cyclic links, mirror disagreement, undersized tables and full
  media. FAT16 included a 501-cluster creation and FAT32 interchange.
  FAT32 fragmentation included a byte check of the last 16 KiB of the
  512 MiB image. The boot-device run used IDE0 on both layouts, both
  TPAs, native partition refusal and overlapping and short HD1K
  partition refusals. FAT.COM on MD1 transferred files on FAT12 and
  FAT16 on both profiles.
- CONFIG recovery fell back to M: after corruption of the newer N:
  record or its format cache. Invalidating both records restored default
  M: storage. A fresh save survived a 62 to 63 KiB restart. During
  FAT12 /FULL creation the forced stop left the FAT, directory and
  existing file unchanged. The host filesystem check passed before
  and after the 62 KiB retry. Both tests used the initial utility build.

### Copy timing

A single RC2014 emulator ran the 63 KiB standalone candidate. Times
include command entry and return to the prompt with USB tracing active.
These are local measurements, not physical RC2014 speed guarantees.

| Operation | Seconds | USB requests | Directory tail reads |
| --- | ---: | ---: | ---: |
| DIR H: | 3.84 | 1024 | 2 |
| 12 KiB D: to H: with verification | 9.61 | 3485 | 6 |
| 120 KiB D: to H: with verification | 16.04 | 6989 | 6 |
| 120 KiB D: to H: without verification | 15.65 | 6536 | 7 |
| 120 KiB H: to B: with verification | 10.75 | 1480 | 1 |
| 120 KiB B: to C: with verification | 10.18 | 0 | 0 |

Both 120 KiB copies extracted from B: and C: matched the independently
decoded IBM 3740 original. The 12 KiB verified copy made six reads of
the final directory sector, below the existing ceiling of ten. An earlier COMPARE run timed
out with concurrent emulators. A second standalone run completed the
same sequence with COMPARE reporting FILES IDENTICAL, followed by both
independent host comparisons.

### Browser coverage

Safari opened the initial offline HTML file, selected the stock HD1K
and HD512 images, offered slice 6 and enabled Download. The HD1K flow
reached Safari's download permission dialog. No browser permission
was granted. The packaged JavaScript with a simulated file picker
and download was tested with both layouts for append at slice 6 and
insertion at slice 7. Output matched the expected bytes in all four
cases. Repeat the end-to-end save in a browser on the final HTML before
claiming browser download qualification.
