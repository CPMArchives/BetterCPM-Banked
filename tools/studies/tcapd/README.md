# Option D qualification on Banked 63 KiB

Isolated study against 3108b466 after #57 and #60. All four emulator runs passed. These tests establish feasibility for the two selected profiles. Keep the production decision open because reserving S7 reduces ordinary RSX capacity and the Standard direct ABI remains unavailable.

## Measurements

| Observation | cpmsim linear | RC2014 with stock RomWBW 3.6.0 |
| --- | ---: | ---: |
| MMS code in unchanged 512-byte fixed slot | 512 | 506 |
| Free pool bytes at start and end of both sessions | 122240 | 244992 |
| Largest COM exercised through FCFFh | 64512 | 64512 |
| System private image, inclusive | 8900h–8EFFh | D600h–DBFFh |
| Linked ANSI / VT52 bytes before test shim | 1513 / 751 | 1513 / 751 |
| Private image bytes with shim and padding | 1536 | 1536 |
| OS stack observed used / available | 26 / 256 | 27 / 256 |
| BDOS stack observed used / available | 42 / 64 | 44 / 64 |
| Ordinary RSX admissions available with S7 reserved | 6 | 6 |

The VT52-only measurement code samples the leading 5Ah fill in the system stack at 6F00h and BDOS stack at 6D2Eh. All seven samples per platform agreed. These are observations through the sample points. They include previous commands and measurement overhead. A matching byte can obscure a write. Firmware, exchange stack, asynchronous interrupt peaks, nested operation and physical hardware remain outside this result.

## What the runs establish

The switching run starts with BASIC and an invalid image. A valid ANSI installation supports paired discovery, TCAP cursor moves, rejection of an out-of-range position, BIOS X followed by BDOS Y, video change and legacy ANSI positioning. Counter RSX state survives SDK MAP, BIG and OVER. Unload removes the counter service. A bad trailing byte is then refused with ANSI still active.

Each of three cycles installs VT52, checks the VT52 ESC Y grammar, attempts a checked ANSI copy with a forced failure just before activation, rechecks VT52, and reinstalls and verifies ANSI. There are six successful queries per personality. BASIC detach removes the binding. Assertions inspect raw escape sequences as well as return codes.

The capacity run verifies that the Standard T2_OPEN helper declines this experimental binding. Six wide leaves load as a group. A seventh is rejected. The sixth counter advances from 01 to 02 to 03 across refusal, a successful switch and a forced rollback. The two runs exercise four forced rollbacks per target.

## Interface and memory review

The private installer consumes a 1536-byte candidate at 1000h and an equally sized rollback area at 2000h in its own TPA. It validates twelve chunks before detach and repeats the stream checksum during copying. This is a fixed-image integrity check. It assumes stable synchronous scratch and successful restoration. It does not read back every destination byte or restore already emitted display output. Warm entry resets parser state. No claim of uninterrupted terminal sessions follows.

Function 182 returns one provider index and the same S7 gate for TCAP and MCON at trial major 127. E selects the operation with bit 7 selecting MCON. Query returns dimensions in HL and flags in B. Standard TCAP 2.0 requires an A selector and a caller-visible facts pointer. The trial neither implements that convention nor allocates its version. The public discovery trial exposes only the transient view. Duplicate service admission, stale cached grants and full routing policy remain open. The release manager still has seven ordinary ordinals.

The linear slot follows the private directory buffer at 8800h and scratch at 8880h, ending 256 bytes below the 9000h split. RomWBW reuses the cold bridge region after installation. Its service-bank alias 5600h–5BFFh lies above the package backup at 4E00h–553Ah and below the second NDR allocation at 5E00h. The fixed MMS module at system address 5600h uses a different mapping. See src/banked/rsx-package.inc, src/banked/rsx-leaf.mac, tools/build_banked.py, tools/build_banked_modules.py, profiles/tpa63 and src/banked/mms/rc/switch.mac. The placement audit covers these layouts and live tests. Production needs explicit linker reservations and recovery-path checks before relying on the gaps.

The 63 KiB RomWBW budget reports 1086/1088 bytes for system, 201/204 for monitor-switch, 256/256 for path-bridge and 128/128 for recovery-return. The last two include trial fragments in existing padding. The resolver allows two exports for the synthetic header. No application gateway or MMS expansion was required. The remaining space is too small to assume production checks will fit unchanged.

## Reproduce

Use a new scratch directory, the verified 1.0.3 seed kit, z80asm, cpmtools and the Banked Python build environment. LAB contains cpmsim, rc2014-usb and RCZ80_std.rom. Only use disposable emulated media. The RC runner tests MD0 assignment and detachment before activating MMS. Run from the repository root with assertions enabled.

```sh
set -e
OUT=$(mktemp -d)
STUDY=tools/studies/tcapd
python3 -B "$STUDY/stage.py" "$OUT/tree"
python3 -B "$OUT/tree/tools/build_banked_tpa.py" "$INPUTS" "$OUT/media" --linear --rom "$LAB/RCZ80_std.rom" --mms
for target in cp r
do
    python3 -B "$STUDY/run.py" "$LAB" "$OUT/media" "$target" "$OUT/tree"
    python3 -B "$STUDY/run.py" "$LAB" "$OUT/media" "$target" "$OUT/tree" limits
done
python3 -B "$STUDY/audit.py" "$OUT/media"
```

The runner writes cp.log, r.log and the two -limits.log captures beside the media. The audit rechecks packed gate offsets, the sampled stack locations and transcript counts. A second isolated build reproduced both tested images byte for byte. SHA-256 before guest injection follows.

| Image | SHA-256 |
| --- | --- |
| drivea.dsk | ea789cac2a39e1a23684a20a3af522da9c5eb89662989f1709008968a83c2073 |
| Banked-USB.ide | 74f9ce9d8af9dfad85f91b7814db56264df981d11a5de459760b863325789255 |

An early combined staging attempt replaced the platform gate stride and cold gateway destination. The final study edits after the profile patches and retains both. An early wide-leaf fixture used a compact workspace offset. The final test uses the 436-byte payload boundary. The VT52 prompt matcher accepts a blank cursor cell. These corrections affect the fixtures only.
