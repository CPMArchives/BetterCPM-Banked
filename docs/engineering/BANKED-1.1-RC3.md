# BetterCP/M Banked 1.1 RC3 qualification

23 December 2026

Both cpmsim and RomWBW require an explicit .DSK, .IMG or .RAW extension
when mounting. The three names can coexist with the same stem. The
extension identifies an image candidate. Drive geometry and media checks
still apply. New images default to .DSK via cpmsim --create or RomWBW
DUP /CREATE. No firmware change is required.

## Results

Two builds produced matching SHA256SUMS for the cpmsim, Slices and
Standalone archives and memory budget. The candidate and RC2 regression
checks passed. Both 62 and 63 KiB profiles passed the RC3 checks on
cpmsim and on emulated RC2014 with RomWBW, using FAT12, FAT16 and FAT32.
The checks write a different marker to each same-stem image, unmount
and check it again. RomWBW MOUNT /DIR shows all three suffixes.
Invalid extensions and missing mount suffixes were rejected.

The packaged offline installer script passed HD1K and HD512 Combo tests
using simulated file selection and download. Both append at slice 6
and insertion at slice 7 preserved all other bytes. The emulated RC2014
booted both generated slice 6 images with both TPA settings. CONFIG
replay, PIP, filesystem checks and guards outside the slice passed.
Physical board and card testing remain separate.

## Safari download verification

Safari opened the packaged offline HTML, detected both original Combo
layouts and offered slice 6 for each. Both downloads matched the boot-tested
outputs byte for byte. Each also matched the original Combo bytes followed
by the corresponding packaged Banked slice.

| Safari download | Bytes | SHA-256 |
| --- | ---: | --- |
| RomWBW-HD1K-Banked-6.img | 59768832 | ec68fa7e6ee9956536bc1b44f79edbe8b24fe68243b1e428d74dc080a8e11212 |
| RomWBW-HD512-Banked-6.img | 59637760 | 41f9623a28cc33f01ee930cbe0563d4fb545cbdc1509feacacc04c02a6d74dda |

## Reproduction

Run from the repository root with the emulator and ROM in LAB.

```sh
python3 -B tools/check_banked_candidate.py build/1.1-rc3
python3 -B tools/check_banked_rc2.py build/1.1-rc3
python3 -B tools/check_banked_rc3.py build/1.1-rc3
for bits in 12 16 32
do
  python3 -B tools/check_banked_rc3.py build/1.1-rc3 --lab "$LAB" --bits "$bits"
done
```

For installer checks, KIT is the extracted Slices package and OUT is
a scratch directory. Include the original Combo files and RomWBW
diskdefs in LAB.

```sh
node tools/check_banked_combo.mjs "$LAB" "$KIT" "$OUT"
for layout in hd1k hd512
do
  python3 -B tools/check_banked_combo.py "$LAB" "$KIT" "$OUT" banked "$layout"
done
```
