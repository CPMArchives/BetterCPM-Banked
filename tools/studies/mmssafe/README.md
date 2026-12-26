# Guarded MMS discovery on Z80

26 December 2026 · [Checks and hashes](results.txt) · [Keyed handler](../mms180/README.md)

The 357-byte DETECT.COM includes a 128-byte local stack and test messages. It reads the normal BDOS version, then the page-zero CALL 5 vector, then only for JP FD00h checks the first five common jump instructions against the two known Banked 1.1 builds. Only this match leads to the keyed call. The skipped message is reachable solely on the pre-call bypass. No pointer returned by a foreign system is followed.

| Guest | cpmsim | RomWBW |
|---|---|---|
| CP/M 2.2 | skipped twice | skipped twice |
| CP/M 3 | skipped twice | skipped twice |
| Standard | 1.4.1 skipped twice | engineering image skipped twice on both emulators |
| Banked 1.1 factory | queried, unavailable | queried, unavailable |
| Banked with strict test MMS | API 1.0 | API 1.0 |

The standard controls ran under real guest OS binaries in emulators. The test used unmodified system regions and private data media. The Banked control suite separately calls 180 directly to measure it. Only DETECT is intended as the portable probe. NEG changes the last expected byte of each known prefix in the client and skips even with MMS installed. A simulated older pointer fails the signature check. Simulated 1.7 and 2.0 distinguish compatible and unsupported majors. The 1.x message does not check a minimum minor.

Strict runs repeat install, return, workload and cold reload tests with the parent kernel and installer sources checked byte for byte. Four BIG passes per target exercise 64,512 bytes. The fixed kernels occupy 512 and 492 bytes respectively with seven additional scratch bytes charged on RomWBW. No change to the 768-byte switcher, XSUB, storage margin or ROM. The client lives in the transient program. The full API remains private in this experiment.

These are compatibility tests for listed images. Recognizing machine instructions is brittle across rebuilds, RSXs and new ports. Another system could match. Do not run with page zero displaced. A future explicit stable marker is preferable for a public library. This test makes no promise about arbitrary users of the same selector or the older key collision.

## Reproduction

Use the parent mms180 environment through dis4, assertions enabled. Work in tools/studies. Run both commands for each v in cp and rc.

```sh
N=safestrict bash mmssafe/test.sh "$v" strict
N=safeextra bash mmssafe/test.sh "$v" extra
```

For controls set SAFE to a private inputs directory and run make.py there with the same tools on PYTHONPATH. Supply the following images there, matching results.txt. Keep the absolute path of tools/studies in STUDIES.

* cp22.dsk and cp3.dsk from udo-munk/z80pack cpmsim/disks/library/cpm22-1.dsk and cpm3-1.dsk. STOCKSIM selects z80pack cpmsim 1.39.
* cpstd.dsk from BetterCPM Standard 1.4.1 distribution 332K. STSIM selects the accompanying built cpmsim. Put its srctools on PATH for all cpmsim runs.
* rc22.img and rc3.img from RomWBW 3.6.0 Binary/hd512_cpm22.img and hd512_cpm3.img. RCSIM selects RC2014 with the parent LAB ROM and IDE header template.
* rcstd.img is Standard's engineering build from tools/build_romwbw.py using the romwbw-hbios profile, system.img. Also use its tools/prepare_romwbw_emulator.py with pinned sources, raw console, output native and pinned emu_avw.rom saved as emu.rom.

```sh
cd "$SAFE"
python3 "$STUDIES/mmssafe/make.py"
for target in cp22 cp3 cpstd rc22 rc3 rcstd
do
  python3 "$STUDIES/mmssafe/controls.py" "$target" > "$target.out" || exit 1
done
FORCE_RC=1 python3 "$STUDIES/mmssafe/controls.py" rcstd >rcstd.rc
cd "$STUDIES"
python3 mmssafe/report.py
```

Initial fixture problems included missing simulator helpers, floppy skew and input pacing, raw IDE media and mismatched disk geometry. The RC2014 Standard boot loader rejected a 130 MiB device before the client ran. Its RW_CAP checks for exactly 16,640 sectors. Supplying that size passed, as did the separate pinned RomWBW 3.5.1 emulator. The report omits local paths and raw terminal logs. Selected build lines follow the checks.
