# BetterCP/M Banked 1.1 distribution acceptance

23 December 2026 · macOS · cpmsim · emulated RC2014 with RomWBW RCZ80_std 3.6.0

The [release manifest](../releases/BANKED-1.1.sha256) identifies the three ZIPs and memory report. Tests use temporary extractions and disposable media. The emulator adds a 1,024-byte IDE header to a copy of Banked-Boot.img. Never write the emulator header to physical media.

## Archive identity

The frozen reference is local tag `banked-1.1-rc3` at `d1969e57`. The release ZIPs use versioned top-level directories without the RC suffix. Only RELEASE.md and its checksum changed inside each tree. The checks cover all archived files, including the installer and on-disk HELP. The raw images reconstructed by the browser match both packaged cpmsim disks.

A clean clone of reviewed commit `51925221` reproduced all three ZIPs and the memory budget byte for byte. The website and repository download names match the local artifacts. Publication and live downloads are separate from these tests.

## Test results

| Package | Checks on the final artifacts | Result |
| --- | --- | --- |
| cpmsim | 63 and 62 KiB launch, TPA reports, maximum COM and oversized COM rejection, CONFIG, CPX, RSX, HELP from A0 and M0 | PASS |
| cpmsim | Create, duplicate refusal, mount, unmount, read-only and writable access, copy, rename, cross-drive rejection, erase and remount | PASS |
| cpmsim | Quick and full format on RAM and IBM 3740 images, cancellation, read-only refusal, sector verification and directory bounds on both profiles | PASS |
| cpmsim | 512 MiB read-only image, RAM disk and write refusal at 63 KiB | PASS |
| Slices | Offline installer on both stock Combo layouts, append at 6 and insert at 7 with adjacent data preserved | PASS |
| Slices | Boot both generated slice 6 images at both TPAs, PIP, CONFIG replay, filesystem checks and unchanged neighboring slices | PASS |
| Slices | Stock CP/M 2.2 installed both layouts at slice 7, rejected protected and occupied targets, verified and booted the installations at 63 KiB | PASS |
| Slices | Banked 62 KiB upgraded modified test copies of both layouts, preserving protected settings, startup data, personal files and surrounding bytes, then booted MAX62 | PASS |
| Slices | Native IDE and SD assignments, ROM disk write protection, RAM disk, bounds, duplicate assignments, reboot and saved settings on both layouts | PASS |
| Standalone | Both profiles created, listed, wrote, dismounted and reopened same-stem .DSK, .IMG and .RAW images on FAT12, FAT16 and FAT32 | PASS |
| Standalone | 512 MiB final allocation block, RAM disk, 63/62/63 KiB transitions, oversize rejection, cold boot and saved CONFIG sectors | PASS |
| Both platforms | BIOS SELDSK and DPB, SDK counter installation, maximum-size COM while TICK remained loaded, service removal and unchanged TPA on both profiles | PASS |
| Browser | Both disk profiles, gzip and uncompressed fallback, command execution, HELP, writable floppy, read-only remount, RAM disk, recovery, halt and reset | PASS |

The extracted JavaScript installer ran with simulated file selection and download. Both slice 6 results matched the hashes of the [earlier Safari downloads](BANKED-1.1-RC3.md#safari-download-verification). The HTML is unchanged. The browser emulator script tests used local responses and a simulated DOM.

Native Banked commands operate on CP/M images stored on FAT. Separately, the firmware's FAT.COM copied individual files to and from FAT12 and FAT16 on both profiles. On the HD1K Combo, a FAT32 file exported at 63 KiB returned at 62 KiB and matched the original bytes.

On disposable Standalone media, corruption of the newest CONFIG record and its format table independently triggered fallback. With both records invalid, defaults loaded and saving a replacement succeeded. An interrupted FAT12 image initialization preserved the existing file and allocation metadata. The retry, directory check and host filesystem checks passed. The test interrupts initialization before metadata publication and does not establish power-loss safety during a commit.

The 63 KiB Standalone transfer test copied a 120 KiB file from the SIG/M 104 floppy image through a 512 MiB mounted image to native slices B: and C:. COMPARE reported identical files. Independent extraction on macOS matched both native copies to the original floppy data.

## Scope

Results apply to the named kits and emulator configuration. No physical hardware, arbitrary firmware, native floppy controllers or general device-driver extensions were qualified. The earlier [RC1](BANKED-1.1-RC1.md), [RC2](BANKED-1.1-RC2.md) and [RC3](BANKED-1.1-RC3.md) records describe additional tests on earlier archives.

## Reproduction

From a clean checkout use a fresh output directory. Z80PACK is a local clone containing the pinned simulator revision. The comparison also requires the frozen RC3 kits and their SHA256SUMS. See the [fixture guide](BANKED-1.1-RC1.md#fixture-setup) and [RC3 extension checks](BANKED-1.1-RC3.md#reproduction).

```sh
python3 -B tools/build_banked_candidate.py --final "$Z80PACK" build/1.1
python3 -B tools/check_banked_11_delivery.py build/1.1 build/1.1-rc3
python3 -B tools/check_banked_candidate.py build/1.1
python3 -B tools/check_banked_rc2.py build/1.1
python3 -B tools/check_banked_rc3.py build/1.1
node tools/check_banked_11_live.mjs
```

For the emulator checks, use the final kit files in place of any previous fixture binaries. SIM and SLICES refer to extracted cpmsim and Slices kits. Launch cpmsim once to build the runtime. Use a new OUT directory. Place both original Combo images and the RomWBW diskdefs in LAB alongside the test ROM, emulator and separate FAT library.

```sh
for bits in 12 16 32
do
    python3 -B tools/check_banked_rc3.py build/1.1 --lab "$LAB" --bits "$bits"
done
python3 -B tools/check_banked_profile_apps.py cpmsim "$SIM"
python3 -B tools/check_banked_profile_apps.py romwbw "$LAB"
python3 -B tools/check_banked_tpa.py "$LAB"
node tools/check_banked_combo.mjs "$LAB" "$SLICES" "$OUT"
for kind in hd1k hd512
do
    python3 -B tools/check_banked_combo.py "$LAB" "$SLICES" "$OUT" banked "$kind"
    python3 -B tools/check_banked_install.py "$LAB" "$SLICES" "$kind" stock
    python3 -B tools/check_banked_install.py "$LAB" "$SLICES" "$kind" 62 --upgrade
    python3 -B tools/check_banked_combo_assign.py "$LAB" "$SLICES" "$kind"
done
python3 -B tools/check_banked_rom_fat.py "$LAB"
python3 -B tools/check_banked_combo_assign.py "$LAB" "$SLICES" hd1k --fat32 "$LAB/Banked-USB.img"
python3 -B tools/check_banked_release.py "$LAB" recovery
python3 -B tools/check_banked_release.py "$LAB" interrupt
python3 -B tools/check_banked_release.py "$LAB" copy
```
