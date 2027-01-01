# Public cold boot after SUBMIT installation

All 133 deliberate returns through BIOS BOOT reached the prompt and completed a new two-command job. Across 65 queued returns, the unread command never appeared and the directory contained no `$$$.SUB` before the next submission. The tests used draft [161](https://github.com/CPMArchives/BetterCPM-Banked/pull/161) at `72c192f6`. The [marker pair study](../pair/README.md) describes the linked images.

| Simulator | Images | Direct returns | Queued returns |
|---|---|---:|---:|
| Stock cpmsim | All 16 cpmsim images | 32 | 32 |
| Instrumented cpmsim | Same 16 | 32 | 32 |
| RC2014 with RomWBW | Maintenance drivers, base 62 and 63, plain and tc 63 | 4 | 1 (base 63) |

Each cpmsim process made two returns. Each RC2014 process made one. The 69 initial boots are excluded from the return counts. All 202 boots ran XPASS and then ECHO TAILOK through SUBMIT.

## What the tests establish

XCOLD reads the WBOOT address from page zero, subtracts three and jumps to BOOT. XTRIP runs XCOLD with XBAD still pending. The runner checks the returned directory for XBAD.COM as a positive control and checks for queue absence again after the final job. Each process uses a disposable copy of a hash-checked image.

Only the 64 instrumented returns establish the internal sequence. At 1200h and 1009h the installed services were intact. The marker was 00h/FFh for direct returns and 10h/EFh for queued returns. At the next 1200h and before entering 5800h, the original 97 bytes at 5800h, 108 at 190Fh and 124 at 4C1Bh matched the input bank. The same comparisons passed at 190Fh, 4C1Bh and 3F33h. At cold B2 (3DF6h) the three installed service bodies matched the seed and the marker was idle. Event columns give hexadecimal PC, 5800h entry count, original match, installed match and both marker bytes in decimal.

This covers public CP/M BIOS BOOT on the listed simulators. RomWBW evidence is behavioral only. HBIOS reset, physical reset, damaged media, direct jumps into retired code and interruptions during marker writes are outside this test. The hard stop on disagreement remains unchanged.

## Replay

Run `python3 -B check.py` here to check the saved records against the pair manifest. This checks recorded observations without rerunning the guests.

For fresh runs use a disposable checkout, Python 3, cpmtools and absolute paths. Set REPO to the checkout, IMAGES to the linked image tree with links.jsonl, STOCK to stock cpmsim, LAB to the cpmsim source tree with the bc_before and bc_after hooks, RC to rc2014-usb and ROM to RCZ80_std.rom. Use a shell with ordinary word splitting such as bash. Run from this directory. These commands replace the six result files.

```bash
set -eu
export PYTHONPATH="$REPO/tools" ROM
unset QUEUED CYCLES
scratch=$(mktemp -d)
cp -R "$LAB" "$scratch/lab"
sh build.sh "$scratch/lab" cold.h
observer="$scratch/lab/cpmsim/cpmsim"
keys=$(grep cpmsim "$IMAGES/links.jsonl" | cut -d'"' -f4)
python3 -B cold.py "$STOCK" "$IMAGES" $keys > ordinary.jsonl
QUEUED=1 python3 -B cold.py "$STOCK" "$IMAGES" $keys > stock-queued.jsonl
python3 -B cold.py "$observer" "$IMAGES" $keys > observed.jsonl
QUEUED=1 python3 -B cold.py "$observer" "$IMAGES" $keys > queued.jsonl
CYCLES=1 python3 -B cold.py "$RC" "$IMAGES" maintenance/{base/romwbw-63,base/romwbw-62,plain/romwbw-63,tc/romwbw-63}/drivers.img > rom.jsonl
QUEUED=1 CYCLES=1 python3 -B cold.py "$RC" "$IMAGES" maintenance/base/romwbw-63/drivers.img > rom-queued.jsonl
python3 -B check.py
```

RC2014 executable SHA-256 was `847abac8ffd1a2c0c5d1c7f436347591256c6f76d5d4e459eb940f5037a2a21e`. ROM SHA-256 was `d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb`.
