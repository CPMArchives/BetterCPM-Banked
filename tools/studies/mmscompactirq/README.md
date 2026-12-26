# Sparse IM 2 console bridge

Isolated BetterCP/M Banked 1.1 study on expanded cpmsim and RCZ80_std RomWBW, 26 December 2026. See [results and event hashes](results.txt) and the [full-table comparison](../mmscompareirq). No production or ROM changes.

## What was tested

The previous WIDE client initialized 257 identical bytes to cover every IM 2 offset. Instead, set I to B0h and install a little-endian pointer to B091h only at the offset supplied by the device. The pinned EmulatorKit rc2014.c set_interrupt uses 78h for live_nonim2, an emulator choice. The cpmsim simio.c int_timer supplies FFh. That pointer spans B0FFh and B100h. The guest installs the handler before selecting IM 2 and restores IM 1 and the saved I on exit. This assumes a known starting mode and exclusive interrupt ownership.

| WIDE active storage | Full | One pointer | Two pointers |
|---|---:|---:|---:|
| Vector bytes | 257 | 2 | 4 |
| Instrumented receiver | 29 | 33 | 33 |
| Count and queue | 17 | 17 | 17 |
| Total bytes | 303 | 52 | 54 |

The vector alone saves 255 bytes in the single case. A four-byte queue check discards further input once 16 bytes accumulate until the client drains it. Over-capacity behavior was not stressed. This is a test queue at B280h, separate from the handler and vectors. The totals exclude setup, drain and state restoration. Six interrupted bytes cover PC, AF and HL. No stack enlargement.

## Delivery

Each cell combines one 16-byte FILL burst and one 16-byte COPY burst. Approximate 8N1 speeds assume 7.3728 MHz. Schedule offsets are relative to the client marker before the BDOS call. Injection occurs at the next emulator sampling point.

| Platform and supplied vector | Start T | 115,200 | 9,600 | 1,000 |
|---|---:|---:|---:|---:|
| cpmsim synthetic timer FFh, single or dual | 40,000 | 32 | 32 | 32 |
| RC default 78h, single | 40,000 | 32 | 32 | 32 |
| RC forced FFh, single | 40,000 | 32 | 32 | 32 |
| RC alternating FFh and 78h, dual | 40,000 | 32 | 32 | 32 |
| RC default 78h, single | 50 | 24 | 32 | 32 |
| RC full-table control | 50 | 24 | 32 | 32 |

RC variations apply only in the instrumented emulator during the marked client intervals. The dual variant chooses by parity of the number of sent bytes. Identical delivery traces are expected because the event stream measures I/O, not vector addresses. cpmsim repeats its normal study timing even when the RC start changes. Its timer is synthetic and host buffering differs from ACIA.

At normal phase the maximum observed RC send-to-read delay was 130 T. With the early schedule the first compact FILL send occurred at 71 T and its first read at 2,991 T, by which point E had replaced A through D. Four losses per fast burst matched the ACIA overruns on both early builds. This client enters with interrupts disabled and the experimental dispatcher enables them only after validation for the selected bulk calls. The shared entry interval explains the exposure. A real enabled caller may differ. Peak delay in results.txt counts surviving characters only. The reporter checks input separately from ABI success.

## Limits

All ten boots passed WIDE, SHARE, INFO, reclaim, preservation and fault markers, 15 selectors at least four times and two BIG checks of 64,512 bytes through FCFFh. Fixed MMS remained 512 bytes on cpmsim and 492 plus seven scratch bytes on RC. The parent 768-byte switcher, 7,552-byte reservation, 22/48 stacks and 16-byte interrupt allowance were retained. WIDE lends its own TPA locations. These tests prove no permanent footprint increase for the isolated builds. They do not demonstrate placement for arbitrary applications. Only the WIDE comparison replaces its vector table. Other test fixtures retain their own instrumentation.

A sparse pointer requires proof of every possible interrupt source and offset. Two slots cover only two specified values. Unknown offsets could redirect execution into unrelated memory. The full table avoids that routing ambiguity but still needs device-specific servicing. IM 1 would require safe low vectors and a reachable proxy across mappings. See [native study](../mmsnative). Require verified board behavior, permanent common storage, console integration, bounded service gaps and overflow qualification before adoption. No general hardware compatibility or continuous serial throughput claim follows.

## Repeat

Use the parent mmscompareirq setup, including its built simulators and EmulatorKit b145b9003d94af73f92cca7f73c0ab1c6be6951d. From tools/studies with fresh prefixes and RCV, PAIR, EARLY, FULLTABLE and QUIET unset, run

```sh
bash mmscompactirq/build.sh
bash mmscompactirq/run.sh isingle
RCV=ff bash mmscompactirq/run.sh iff
PAIR=1 bash mmscompactirq/run.sh idual
EARLY=1 bash mmscompactirq/run.sh iearly
FULLTABLE=1 EARLY=1 bash mmscompactirq/run.sh ifull
python3 mmscompactirq/report.py
```

An initial dual build stopped before boot because PAIR also selected an unrelated parent generator option. The runner now hides it during that step. Only completed runs appear in the results.
