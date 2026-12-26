# MMS Q10.5 · Application buffers across 63 KiB

26 December 2026 · [Measured results](results.txt) · [Parent gateway trial](../mmsunmap/README.md)

Both expanded emulator profiles passed. Every byte of 0100h–FCFFh can serve as READ and WRITE payload with suitable placement of caller state. This does not guarantee all lengths at once, arbitrary packet placement or safe overlap with live code. No production changes.

## Private test interface

The old B000h–BFFFh restriction kept transfers visible after switching banks. For READ and WRITE, DE now selects an aligned 256-byte request page at 9000h–FC00h. Other test services retain AA00h. Six instruction operands are updated under exclusive access. Nonempty payloads must stay inside the TPA without wrapping and avoid the request page and the page containing the active service SP. The caller keeps a high stack with headroom and protects all other live frames and code. The checks assume cooperating callers.

Continuously visible chunks use LDIR. Chunks starting below 9000h on cpmsim or 8000h on RomWBW use a byte loop alternating bank selectors. The mover runs temporarily in already shadowed switcher space at FF4Fh or FE93h respectively and restores the system mapping. COPY and RESIZE retain internal scratch access. MAP rules are unchanged. The experiment masks interrupts. Responsiveness during long copies, reentry, production bank ownership and physical hardware remain unqualified.

## Space and time

| Profile | Fixed MMS incl. scratch | Temporary mover | Service end exclusive | Gap before next boundary | 4 KiB low / high READ T-states | Low / high WRITE |
|---|---:|---:|---:|---:|---:|---:|
| cpmsim | 512 | 19 | 13ACh | 12 | 600335 / 329883 | 788183 / 516741 |
| RC2014 RomWBW | 499 | 29 | 13CDh | 51 | 690017 / 289062 | 837242 / 435297 |

Timing includes instrumentation at 3FFFh and B001h with object offset 65,533. The first layout exceeded the cpmsim helper boundary by 29 bytes. Reserve 03B0h–03FFh for packet setup and the mover template (63 and 73 bytes used). This leaves 20 bytes between the 412-byte FDF and the reservation. Storage stays at 7,680 bytes after boot, XSUB at 510 bytes separately and the switcher at 768 bytes.

## Evidence and repeat procedure

Two guest programs write patterns to a 128 KiB object at offset 65,533, check the source, complement local data, read back and verify. The first uses 0100h–DFFFh with code at E400h, packet E000h and SP E200h. The second uses B000h–FCFFh with code at 2000h, packet AA00h and SP B000h. Their union covers 64,512 bytes per direction. Checks include page zero and switcher preservation, a shifted reread, seven guarded 4 KiB transfers, zero length, invalid packets, page overlap, out-of-range and wrapping requests. A rejected 129-byte transfer checks both sides for changes.

The integrated regression covers all 15 services including mapped release, XSUB, 20 format trials, four image comparisons and four BIG checks per emulator. A formerly invalid 293-byte WRITE at BFFFh is now legal so the negative case starts at FCFFh.

Follow the [sector ID setup](../mmsids/README.md) through fdfbin. From tools/studies with assertions enabled and unused run prefixes, run

```sh
set -e
for v in cp rc
do
  N=full bash mmsbuffers/test.sh "$v" full
  N=probe bash mmsbuffers/test.sh "$v" probe
done
python3 mmsbuffers/report.py full probe
```

The report compares generated service inputs across runs, checks log counts and listing bounds, and summarizes trace markers. Selected build and regression lines follow the report in results.txt.
