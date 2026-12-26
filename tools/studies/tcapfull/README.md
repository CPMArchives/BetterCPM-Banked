# TCAP Q2.1.4 full ANSI trial

Based on Banked 4dec2c0a with Phase F MMS. This extends the small routing comparison in PR #57. Only a disposable source copy receives the monitor changes. No production ABI is proposed.

## Reproduction

Run at repository root with the Banked build prerequisites including z80asm, cpmtools and Python with assertions enabled. Set INPUTS to the verified 1.0.3 seed directory and LAB to the emulator directory containing cpmsim, rc2014-usb and stock RCZ80_std.rom (tested with RomWBW 3.6.0). Use disposable images only. The RomWBW run exercises MD0 assignment, detachment and MMS activation.

```sh
OUT=$(mktemp -d)
python3 -B tools/studies/tcapfull/stage.py "$OUT/tree"
python3 -B "$OUT/tree/tools/build_banked_tpa.py" "$INPUTS" "$OUT/first" --linear --rom "$LAB/RCZ80_std.rom" --mms
for target in cp r
do
  python3 -B tools/studies/tcapfull/run.py "$LAB" "$OUT/first" "$target" "$OUT/tree" || exit 1
done
```

Expect PASS cp and PASS r. Raw terminal captures in the first directory are cp.log and r.log. The initial probe reversed rows and columns. The corrected 80 by 24 assertion uses HL=5018h.

## Results on disposable media

| Check | cpmsim | RomWBW emulator |
| --- | --- | --- |
| Fixed MMS code verified against padded 512-byte slot | 512 bytes | 506 bytes |
| Free MMS bytes before and after | 122240 | 244992 |
| ANSI linked / copied bytes | 1513 / 1536 | 1513 / 1536 |
| Trial system address | 8900h–8EFFh | D600h–DBFFh |
| COM through FCFFh / oversized COM | 64512 bytes / refused | 64512 bytes / refused |
| SDK MAP and counter RSX load, use and unload | pass | pass |
| Invalid replacement during ANSI | BASIC recovered | BASIC recovered |

The staged historical ANSI module uses platform I/O. Its MCON entry and a private TCAP probe share state. Before and after the guest and RSX tests, positioning at zero-based (5,10) produced BIOS X and BDOS Y at adjacent columns 11 and 12 on row 6, then column 13. Video changes, BDOS string output and legacy cursor movement also matched the expected bytes. Explicit BASIC detach and reinstall worked. Changing the last padding byte failed validation both idle and active. The active case lost the old provider.

## Interpretation

This tests a system manager with a loadable personality. It costs no extra common gateway bytes, MMS objects or terminal RSX ordinal. The RomWBW monitor switch grew from 71 to 195 of 204 bytes. The cpmsim slot is below 9000h above directory scratch. The RomWBW slot reuses cold storage and aliases service offsets 5600h–5BFFh above the RSX backup. Audit every alias and lifetime before reservation. Public MMS mappings exclude BIOS and BDOS while mapped under Q10.5. Cached images could still be copied from MMS.

Only one build-matched image, a private selector and selected operations were exercised. No public discovery, full ANSI conformance, stack and interrupt qualification, durable rollback, other layouts or physical hardware were tested. Next compare prevalidation and recovery with two distinct providers.
