# Option D with seven ordinary RSX slots and direct TCAP calls

Isolated Q2.1.4 experiment on 3108b466 after #57 and #60. This study runs independently of #62. It retains checked replacement and recovers the ordinary slot and client compatibility lost in that experiment. No shipping profile is edited.

## Design

At COM launch with a live personality, the trial copies two eight-byte entry stubs and eight bytes of facts into the application view at 0040h, 0048h and 0050h. Function 182 checks the entire copy before including the terminal in the provider search. TCAP 2.0 and MCON 1.0 share one index. The platform flags are 2 and 32 respectively for cpmsim and RomWBW. Ordinary package admission rejects both reserved names. Nine providers can project ten entries including NDR, the two terminal entries and seven ordinary exports.

The stubs pass the operation in L and the original C in H through private BDOS functions F7h and F8h. The manager checks for a live binding. TCAP query returns the caller-visible facts and preserves BC and DE. F9h measures stack use only on VT52. The application includes the existing tcap2.inc unchanged. No change to the MMS fixed module or the common gateway is required.

The installer checks 13 records against the expected CRC, saves the slot in transient memory at 2000h, selects BASIC during replacement and checks the incoming stream again during copying. A forced failure after copying but before activation restores the saved slot and binding. The saved bytes are trusted. An error reading the backup leaves BASIC selected. The procedure does not verify restored RAM independently, reverse physical output, or handle interruption in mid-copy.

## Measurements

| Observation | cpmsim linear | RC2014 with stock RomWBW 3.6.0 |
| --- | ---: | ---: |
| MMS bytes compared against the fixed 512-byte slot with padding | 512 | 506 |
| Free MMS bytes at each session start and end | 122240 | 244992 |
| Largest COM exercised through FCFFh | 64512 | 64512 |
| Private slot | 8900h–8F7Fh | D600h–DC7Fh |
| ANSI / VT52 bytes before test code and padding | 1513 / 751 | 1513 / 751 |
| Total private slot bytes | 1664 | 1664 |
| OS stack observed used / available | 26 / 256 | 27 / 256 |
| BDOS stack observed used / available | 42 / 64 | 44 / 64 |

The free figures are endpoint checks. The VT52 diagnostic samples remaining 5Ah fill in the 256 bytes below 6F00h and the 64 bytes starting at 6D2Eh. Matching bytes may mask writes. Measurements include earlier commands and diagnostic overhead. They do not bound interrupt, nested, exchange or firmware stack use.

On cpmsim the slot follows the 8800h directory buffer and 8880h scratch with 128 bytes remaining below 9000h. On RomWBW it reuses cold bridge space. Its service-bank alias 5600h–5C7Fh lies above package backup at 4E00h–553Ah and 384 bytes below the second NDR at 5E00h. The system mapping of MMS at 5600h is distinct. The RomWBW build reports system 1079/1088, launch 492/512, monitor-switch 201/204, path-bridge 245/256 and recovery-return 128/128 including padding.

## Three fresh boots on each emulator

- Switching checks BASIC absence and invalid installation, ANSI discovery, counter load and unload, SDK MAP, a maximum COM and refusal of the next size. A bad trailing byte leaves ANSI active. Three cycles switch to VT52, force rollback from ANSI, verify VT52 again and reinstall ANSI. Each protocol is probed six times.
- Limits opens through the existing helper, rejects conflicting TCAP and MCON names, then admits seven wide leaves together and rejects an eighth. The last counter reaches 01, 02 and 03 across refusal, switching and a fourth forced rollback. On both personalities the guard changes each public byte individually and checks lookup refusal, tests BAT refusal, restores the route, exercises operations 1–7 and unknown selectors 8–255, detaches and checks cached-call refusal.
- Coexistence checks all ten RSX LIST entries, STAT MEM and CONFIG /SHOW with the seven wide leaves present. It verifies the seventh counter across a switch to VT52 and checks return to ANSI.

The probes also exercise MCON reset and unsupported operation, cursor range checks, consecutive BIOS and BDOS characters, reverse video and legacy escape sequences. Every session ends in BASIC. RomWBW sessions check refusal while MD0 is assigned before activating MMS on disposable media.

## Integration limits

The trial adds 128 bytes to the private slot used in #62. Formalize the linker reservations and check the cold and recovery lifetimes, private selectors and page-zero ownership before shipping. The lookup guard cannot protect a cached pointer after its caller rewrites the stubs. Launch-time copying can itself affect a program that expects this range to persist. Compatibility here covers the unchanged helper and tested operations. Other loaders, arbitrary binaries, interrupts and hardware remain unqualified.

## Reproduce

Use a new scratch directory, the verified 1.0.3 seed kit, z80asm, cpmtools and the Banked Python build environment. LAB contains cpmsim, rc2014-usb and RCZ80_std.rom. Only use disposable emulated media. The RC runner tests MD0 assignment and detachment before activating MMS. Run from the repository root with assertions enabled.

```sh
set -e
OUT=$(mktemp -d)
STUDY=tools/studies/tcap7
python3 -B "$STUDY/stage.py" "$OUT/tree"
python3 -B "$OUT/tree/tools/build_banked_tpa.py" "$INPUTS" "$OUT/media" --linear --rom "$LAB/RCZ80_std.rom" --mms
for target in cp r
do
    python3 -B "$STUDY/run.py" "$LAB" "$OUT/media" "$target" "$OUT/tree"
    python3 -B "$STUDY/run.py" "$LAB" "$OUT/media" "$target" "$OUT/tree" limits
    python3 -B "$STUDY/run.py" "$LAB" "$OUT/media" "$target" "$OUT/tree" coexist
done
python3 -B "$STUDY/audit.py" "$OUT/media" "$OUT/tree"
```

The runner writes cp.log, r.log and the -limits.log and -coexist.log captures beside the media. The audit rechecks packed gate offsets, the sampled stack locations and transcript counts. A second isolated build reproduced both tested images byte for byte. SHA-256 before guest injection follows.

| Image | SHA-256 |
| --- | --- |
| drivea.dsk | 83704be33e66d0839828866c82aab604942dc71085ca2b37ab28629e08aa0dea |
| Banked-USB.ide | e530947ae74f0ff43ae88a8b3a55706a0335d33851885398ac98e6e05021eda2 |
