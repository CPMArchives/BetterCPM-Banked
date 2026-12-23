# BetterCP/M Banked 1.1 distribution acceptance

23 December 2026 · macOS · cpmsim · emulated RC2014 with RomWBW RCZ80_std 3.6.0

The [release manifest](../releases/BANKED-1.1.sha256) identifies the three ZIPs and memory report. Tests use temporary extractions and disposable media. The emulator adds a 1,024-byte IDE header to a copy of Banked-Boot.img. Never write the emulator header to physical media.

## Archive identity

The frozen reference is local tag `banked-1.1-rc3` at `d1969e57`. The release ZIPs use versioned top-level directories without the RC suffix. Only RELEASE.md and its checksum changed inside each tree. The checks cover all archived files, including the installer and on-disk HELP. The raw images reconstructed by the browser match both packaged cpmsim disks.

## Reproduction

From a clean checkout use a fresh output directory. Z80PACK is a local clone containing the pinned simulator revision. The comparison also requires the frozen RC3 kits and their SHA256SUMS. See the [fixture guide](BANKED-1.1-RC1.md#fixture-setup) and [RC3 extension checks](BANKED-1.1-RC3.md#reproduction).

```sh
python3 -B tools/build_banked_candidate.py --final "$Z80PACK" build/1.1
python3 -B tools/check_banked_11_delivery.py build/1.1 build/1.1-rc3
python3 -B tools/check_banked_candidate.py build/1.1
python3 -B tools/check_banked_rc2.py build/1.1
python3 -B tools/check_banked_rc3.py build/1.1
node tools/check_banked_11_live.mjs
```

For the emulator checks, use the final kit files in place of any previous fixture binaries. SIM and SLICES refer to extracted cpmsim and Slices kits. Launch cpmsim once to build the runtime. Use a new OUT directory. Place both original Combo images and the RomWBW diskdefs in LAB alongside the test ROM, emulator and separate FAT library.

```sh
for bits in 12 16 32
do
    python3 -B tools/check_banked_rc3.py build/1.1 --lab "$LAB" --bits "$bits"
done
python3 -B tools/check_banked_profile_apps.py cpmsim "$SIM"
python3 -B tools/check_banked_profile_apps.py romwbw "$LAB"
python3 -B tools/check_banked_tpa.py "$LAB"
node tools/check_banked_combo.mjs "$LAB" "$SLICES" "$OUT"
for kind in hd1k hd512
do
    python3 -B tools/check_banked_combo.py "$LAB" "$SLICES" "$OUT" banked "$kind"
    python3 -B tools/check_banked_install.py "$LAB" "$SLICES" "$kind" stock
    python3 -B tools/check_banked_install.py "$LAB" "$SLICES" "$kind" 62 --upgrade
    python3 -B tools/check_banked_combo_assign.py "$LAB" "$SLICES" "$kind"
done
python3 -B tools/check_banked_rom_fat.py "$LAB"
python3 -B tools/check_banked_combo_assign.py "$LAB" "$SLICES" hd1k --fat32 "$LAB/Banked-USB.img"
python3 -B tools/check_banked_release.py "$LAB" recovery
python3 -B tools/check_banked_release.py "$LAB" interrupt
```
