# Z-System screen definitions

The 26 December 2026 survey found **168 records with 96 distinct byte patterns**. These counts describe records. Several names refer to variants of one terminal. The two TCP files exclude the no-selection entry and version trailer. The individual files include NULLTCAP.

| Source | Standard | Extended strings | Indexed graphics |
| --- | ---: | ---: | ---: |
| TORONTO user 4, Z3TCAPX.LBR, Z3TCAPX.TCP 2.8 | 0 | 7 | 0 |
| TORONTO user 4, Z3TCAP27.LBR, Z3TCAP.TCP 2.7 | 77 | 0 | 0 |
| RomWBW Common/Z3/u15/Z3TCAP.LBR | 72 | 2 | 10 |

The 84 individual records also matched the files extracted from TCSEL32B's Z3TCAP.LYR. Count the collection once. The RomWBW LBR SHA-256 is 7c9ae738aab1af9fac5e7d91d11c1ca8d0e048240331a787a719657a8de07fac.

## What the graphics fields say

The 2.8 database covers ANSI, Commodore 128, Heath H19, Qume QVT-102, TPC1, Wyse 50 and Wyse 60. The first six graphics entries describe four corners and two lines. Two blocks and five junctions follow. TPC1 supplies ASCII substitutes. The ANSI entry uses a different graphics convention from DEC. Its source questions physical compatibility.

The individual files add two Kaypro TurboROM variants with string tables. Indexed records include ADAM, CYBER87D, CYBER87M, HEATHX, NULLTCAP, NZDEC23D, QUME102, TVI914, VECTOR4 and WYSE50D. The VT-100D definition NZDEC23D matches the [Banked DEC adapter](../../../src/banked/tcap/direct.mac) for both character-set designations and all eight strokes. VECTOR4 supplies ASCII straight lines. NULLTCAP has no usable table. ADAM lacks the expected flag, CYBER87M has a gap and both Cyber tables contain an embedded zero. Retain these details for review.

The survey keeps the labels, source identifiers, raw flags, arrows, delay bytes, control fields, graphics offsets, glyphs and record hashes. It does not infer rows or columns from terminal names. A stored byte sequence alone establishes neither host support nor compatibility with the Banked seven-bit output path.

## Reproduce

Use unar to expand the three LBR archives into separate directories. It also expands the crunched TCP members. Run from this directory with Python 3 and the extracted paths.

```sh
python3 -B catalog.py Z3TCAPX/Z3TCAPX.TCP Z3TCAP27/Z3TCAP.TCP Z3TCAP >catalog.json
python3 -B verify.py Z3TCAPX/Z3TCAPX.TCP Z3TCAP27/Z3TCAP.TCP Z3TCAP
```

The JSON represents control fields as hex, never terminal output. The parser targets these sources only. Z3TCAPX.Z80 documents the terminated strings. VLIB4D's NZTCAPD.Z80 describes the byte 13 offset and packed glyph table. The older KPXTCAP4 layout has a different field order and is outside these counts. No external database, new driver or automatic activation ships with this study.
