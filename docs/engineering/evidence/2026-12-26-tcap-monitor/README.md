# Banked TCAP operator integration

This opt-in build carries forward the seven-slot design from #64. It uses the regular system builder in a temporary checkout. It assembles the two personality images from source, places them in MONITOR.COM, and reads the command and fixed MMS bytes back from the resulting filesystems. No diagnostic F9h handler or forced-failure mode is in the profile. The tests add clients and one damaged copy to disposable media. They use the packaged MONITOR.COM for normal selection.

| Budget or observation | cpmsim | RC2014, RomWBW 3.6.0 |
| --- | ---: | ---: |
| Resident MMS bytes | 512 | 506 |
| Maximum 63K COM | 64512 | 64512 |
| Free MMS bytes at entry and exit | 122240 | 244992 |
| Private personality slot | 8900h–8FFFh | D600h–DCFFh |
| 62K BASIC fallback maximum | 63488 | 63488 |

The initial combined build exceeded the 2048-byte RSX leaf manager limit. The revised name check passes B=6 to the existing header comparison. RomWBW reports 2043 bytes standalone and 2047 with shells. Its path bridge uses 253/256, the switch uses 190/204 and the recovery return region uses 128/128 including padding. The cpmsim slot ends at the private bank boundary. Staging checks the known layout inputs and assembly limits. Other extensions need their own combined link and run.

## Reproduction

Use a verified 1.0.3 kit, the Banked Python environment, z80asm and cpmtools. LAB contains cpmsim, rc2014-usb and the stock RCZ80_std.rom. Use fresh output directories and disposable emulator media. The RomWBW tests exercise MD0 assignment, refusal and detachment before activation. Never point a test at a real disk.

The standalone source is based on 8a38b347. For the shell variant use the same added files on the #66 tree at 8b4463d1, which also supplies tools/shell13/nest.mac. No shell code is imported into the standalone branch. Set OUT to an absolute scratch directory.

```sh
set -e
python3 -B tools/build_banked_tcap.py "$KIT" "$OUT/standalone" --rom "$LAB/RCZ80_std.rom"
python3 -B tools/build_banked_linear.py "$KIT" "$OUT/low/disks/drivea.dsk"
python3 -B tools/tcap/check.py "$LAB" "$OUT/standalone" cp fallback "$OUT/low/disks/drivea.dsk"
python3 -B tools/tcap/check.py "$LAB" "$OUT/standalone" r fallback
for target in cp r
do
    python3 -B tools/tcap/check.py "$LAB" "$OUT/standalone" "$target" full
done
# From the combined checkout
python3 -B tools/build_banked_tcap.py "$KIT" "$OUT/shells" --shells --rom "$LAB/RCZ80_std.rom"
for target in cp r
do
    python3 -B tools/tcap/check.py "$LAB" "$OUT/shells" "$target" shells
done
python3 -B tools/tcap/audit.py "$OUT/standalone" "$OUT/shells"
```

SHA256SUMS covers the two linear disks, two emulator IDEs and two raw boot images before disposable test injection. All six were reproduced byte for byte. The cpmsim fallback uses a separate low disk and a copy of the high command under another name. The RomWBW fallback boots the portable path of the dual image. The high MMS budget does not apply to the running fallback.

The full tests check paired discovery, BIOS and BDOS output, a damaged VT52 image while ANSI is live, duplicate names, ten visible services, seven ordinary leaves, refusal of an eighth, counter continuity, foreign page-zero contents, selector errors, detachment and stale-call refusal. The shell runs instead exercise a three-level maximum-COM launch and return under each personality. These are emulator results. No physical hardware, power interruption, arbitrary third-party page-zero use or simultaneous ECP and file-association integration is claimed.
