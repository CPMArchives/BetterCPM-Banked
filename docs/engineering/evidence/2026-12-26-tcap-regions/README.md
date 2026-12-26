# TCAP screen and region qualification

The [client library and TDEMO](../../../../sdk/banked/tcap/README.md) build on the optional MONITOR profile in #67. The image below is a replay of the DEC System information frame (archived under the original help filename). Colors and font are presentation choices. Text, reverse video and line segments come from the captured output. The SVG draws each decoded DEC stroke to the edges of its cell.

![Tools menu with System information](help.svg)

## Replay without an emulator

Run `python3 -B docs/engineering/evidence/2026-12-26-tcap-regions/frames.py` from the repository root. An optional output filename regenerates the SVG. The two frames files hold fifteen raw output segments per platform, each compressed with zlib and encoded in base64. Replay discards the desk's command echo up to the last scroll-margin reset. It interprets only the host renderer sequences present here. Unrecognized display operations fail the comparison.

For all three 80 × 24 profiles, the two popup closes restored all 1,920 cells, their strong bits, normal rendition and the parent's cursor. Neither open changed cells outside its bounds. All five frames agreed across platforms. DEC replay checks the graphics designations, junctions, corners and return to ASCII before comparing equivalent characters with ANSI and VT52. Both fallback streams reject any graphics designation during replay. The captured VT52 host path uses more bytes on each restoration because it resets rendition for individual characters. Measured bytes include positioning and attribute changes.

| Host bytes | Tools open | Status open | Status close | Tools close |
| --- | ---: | ---: | ---: | ---: |
| DEC | 3654 | 8355 | 4167 | 1704 |
| ANSI | 3282 | 7995 | 3957 | 1512 |
| VT52 | 4824 | 11505 | 5717 | 2240 |

## Full test

Use the Banked 1.0.3 input kit, Python, z80asm, cpmtools and the cpmsim, rc2014-usb and stock RCZ80_std.rom lab files. Use fresh output directories and disposable media. The RomWBW high test detaches MD0 and initializes MMS in the emulator.

```sh
set -e
python3 -B tools/build_banked_tcap.py "$KIT" "$OUT/high" --rom "$LAB/RCZ80_std.rom"
python3 -B tools/build_banked_linear.py "$KIT" "$OUT/low/disks/drivea.dsk"
for target in cp r r62
do
    python3 -B tools/tcap/screens.py "$LAB" "$OUT/high" "$target" "$OUT/$target"
done
python3 -B tools/tcap/screens.py "$LAB" "$OUT/low" cp62 "$OUT/cp62"
python3 -B tools/tcap/replay.py "$OUT/cp" "$OUT/r"
```

The high tests read back the packaged TDEMO before adding a separate test client. The guest checks the right edge, control bytes, literal dollar signs, scrolling, invalid and overflowing rectangles, the last screen cell, depth refusal, token exhaustion, covered and stale owners, route refusal and an altered page-zero stub. The interactive run uses T, Enter, Esc and Esc. It also opens File, View and Help, switches from System information to Details and quits with both layers open. The guest accepts two nested 10 by 48 rectangles and refuses 11 rows or 49 columns. The 62K paths show the plain fallback and run a 63,488-byte COM. The separate cpmsim low disk receives a temporary demo copy. High paths run a 64,512-byte COM and recover their starting free MMS counts of 122,240 and 244,992 bytes respectively.

The 7,538-byte demo occupies 59 CP/M records after 1Ah padding. SHA256SUMS identifies the standalone images. The integrated build with main at 96c059f2 retains the 512-byte cpmsim and 506-byte RomWBW MMS modules. The profile switch now accepts a third checked image. Its reserved tracks and MONITOR.COM must match. The earlier shell integration run predates this revision. No physical display, other geometry, asynchronous output, cross-program restoration or shared virtual console is covered.
