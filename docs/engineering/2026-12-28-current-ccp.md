# Offline CCP replacement on current Banked images

28 December 2026 · PR #111 · Developer regression passed, independent review requested

The [six receipts](evidence/2026-12-28-current-ccp.json) cover five raw images. The enabled RomWBW disk supplies both automatic and manual boots. Both boot choices used byte-identical installed images. Every restoration matched the whole original disk before startup. A fresh build matched all five original 4856a363 images byte for byte.

| Platform | Mode | Largest COM executed | Installed Mini | Restored default |
| --- | --- | --- | --- | --- |
| cpmsim | 63K plain | 64,512 | Pass | Pass |
| cpmsim | 63K MMS | 64,512 | Pass | Pass |
| cpmsim | 62K fallback | 63,488 | Pass | Pass |
| RomWBW | 63K plain | 64,512 | Pass | Pass |
| RomWBW | 63K MMS | 64,512 | Pass | Pass |
| RomWBW | 62K manual 6 | 63,488 | Pass | Pass |

The MMS build reports 512 resident bytes on cpmsim and 506 plus six padding bytes on RomWBW. Replacement leaves the resident area unchanged. The original GET finding passed independent retest on the previous head. Its published R2 maintenance follow-up remains separate.

## Reproduce

Use the extracted 1.0.3 seed, Udo Munk z80asm, Python 3, Git, cpmtools, Banked cpmsim, RC2014 rc2014-usb and the stock RCZ80_std 3.6.0 ROM. Use a new output directory. Tests use private emulator media, including fresh emulated MD0. Never use a live device.

```sh
python3 -B tools/build_banked_13.py "$KIT" "$OUT" "$ROM"
make test-banked-replacement IMAGES="$OUT" CPMSIM="$SIM" RC2014="$RC" ROM="$ROM"
```

The target combines the standalone suite, a five-image CLI audit and six emulator runs. Development ran these constituent checks separately, with the six emulator sessions in parallel. The standalone 16 builds and 44 sessions matched [the previous receipt](evidence/2026-12-28-command-replacement/direct.json). The reference installer now verifies the installation record, boot and recovery linkage, core CRC and command jump. The regression rejects an empty disk, missing system, slot alone and signature alone. An intact system with a destroyed CCP can still be repaired.

For current media the CLI audit checks 26 refused installs with unchanged inputs and no output, including malformed packages, missing system code, conflicts between dual views and damage to the selector. It also repairs damage confined to the fallback tail. The emulator harness independently compares the installed disk against explicit byte ranges, exercises an invalid installed CRC through the recovery menu, then boots Mini, checks Ctrl-C, COM handoff and IOBYTE recovery. The restored default runs the warm suite and the GET and dynamic CPX tests with maximum COM execution before and after unload. The emulator mounts the first slice privately. Whole-image host checks cover the remaining slices.

## Use the offline tool

Work on unmounted copies. Outputs must be new files. For a raw cpmsim drivea.dsk use the following sequence.

```sh
tool=tools/build_banked_commands.py
python3 -B "$tool" extract drivea.dsk original.ccp
python3 -B "$tool" mini mini.ccp
python3 -B "$tool" install drivea.dsk mini.ccp installed.dsk
python3 -B "$tool" install installed.dsk original.ccp restored.dsk
cmp drivea.dsk restored.dsk
```

For RomWBW start with raw Banked-Boot.img, without the IDE header.

```sh
python3 -B "$tool" extract Banked-Boot.img original.pair
python3 -B "$tool" mini mini.pair --dual
python3 -B "$tool" install Banked-Boot.img mini.pair installed.img
python3 -B "$tool" install installed.img original.pair restored.img
cmp Banked-Boot.img restored.img
```

The reference disk uses a single 8,704-byte BCP1 package at offset 29,056. Current cpmsim uses offset 61,824. The 17,408-byte RomWBW host file concatenates two complete BCP1 packages in automatic then manual order. The first 7,296 bytes must agree. The 1,408-byte manual tail starts at sector 239. The selector remains unchanged. Saving just the contiguous automatic slot loses the original fallback tail.

The original Mini expects a separate B drive. The new single-volume Mini runs A0 COM names of up to eight characters with a simple command tail. It has no CPX or startup script interpreter. On MMS boots the kernel writes a word at 1E81h before entering the shell. The initial port placed its filename loop there and hung on the first command. Mini now reserves that operand, selects A0, sets DMA to 0080h and uses the existing checked MMSINIT or MRECOVER guard. RomWBW MMS remains opt-in following MD0 ownership checks.

The [catalog](../../tools/banked_ccp_media.json) pairs each qualified boot-area SHA-256 with the matched default and Mini file hashes, in that order. Hashing zeros only the mapped CCP locations in the first 128 KiB. This permits repair of a damaged slot and changes in filesystem data. Other boot-area changes, including unqualified configurations, require a new review. The audit prints candidate identities from clean builds. Review changed bytes and rerun qualification before accepting them. A valid BCP1 alone cannot establish core compatibility.

These results cover offline replacement on the listed emulators. Live exchange, third-party shells, physical hardware and full release qualification remain open. Please rerun independently on the PR head and reconcile the [candidate](decisions/pending/2026-12-28-banked-current-ccp.md) with the standalone record under EDR-0861.
