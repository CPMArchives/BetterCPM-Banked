# TCAP screen and region qualification

The [client library and TDEMO](../../../../sdk/banked/tcap/README.md) build on the optional MONITOR profile in #67. The image below is a replay of the ANSI Help frame. Colors and font are presentation choices. Text and reverse-video cells come from the captured output.

![File menu with overlapping Help dialog](help.svg)

## Replay without an emulator

Run `python3 -B docs/engineering/evidence/2026-12-26-tcap-regions/frames.py` from the repository root. An optional output filename regenerates the SVG. The two frames files hold ten raw output segments per platform, each compressed with zlib and encoded in base64. Replay discards the desk's command echo up to the last scroll-margin reset. It interprets only the host renderer sequences present here. Unrecognized display operations fail the comparison.

For both 24 × 80 personalities, the two popup closes restored all 1,920 cells, their strong bits, normal rendition and the parent's cursor. Neither open changed cells outside its bounds. All five text frames agreed across personalities and platforms. The captured VT52 host path uses more bytes on each restoration because it resets rendition for individual characters. Measured bytes include positioning and attribute changes.

| Host bytes | File open | Help open | Help close | File close |
| --- | ---: | ---: | ---: | ---: |
| ANSI | 2774 | 2595 | 1282 | 1373 |
| VT52 | 4098 | 3775 | 1872 | 2035 |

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

The high tests read back the packaged TDEMO before adding a separate test client. The guest checks the right edge, control bytes, literal dollar signs, scrolling, invalid and overflowing rectangles, the last screen cell, depth refusal, token exhaustion, covered and stale owners, route refusal and an altered page-zero stub. The interactive run uses F, H, Esc, Esc and Q. The 62K paths show the plain fallback and run a 63,488-byte COM. The separate cpmsim low disk receives a temporary demo copy. High paths run a 64,512-byte COM and recover their starting free MMS counts of 122,240 and 244,992 bytes respectively.

The first filesystem comparison caught a 21-byte padding difference. The final build explicitly pads the 4,459-byte demo with 1Ah to 35 records. It reproduced the tested disk images byte for byte. SHA256SUMS identifies the standalone images. The first 131,072 bytes of the linear disk and the corresponding RomWBW slice matched #67 exactly, including the 512-byte cpmsim and 506-byte RomWBW MMS modules. This comparison also passed against the corresponding shell-enabled images at #66 revision 8b4463d1. The combined cpmsim screen run passed. The RomWBW screen run used the standalone profile. No physical display, other geometry, asynchronous output, cross-program restoration or shared virtual console is covered.
