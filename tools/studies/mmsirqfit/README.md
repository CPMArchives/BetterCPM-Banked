# Housing the compact console bridge inside the existing MMS reservation

26 December 2026. Isolated BetterCP/M Banked 1.1 on expanded cpmsim and emulated RCZ80_std RomWBW 3.6.0. [Checked results](results.txt) and [earlier client-hosted bridge](../mmscompactirq). No shipping source, ROM or original disk changes.

## Finding

An installed banked template and a temporary switcher overlay fit. Permanent common residency remains unproven. The WIDE application no longer installs the handler or supplies a vector or queue. The banked service installs them for selected COPY and FILL calls, disables the route before returning and restores the switcher. This does not provide an always-active console service.

| Bytes | cpmsim | RomWBW |
|---|---:|---:|
| Fixed MMS with scratch | 512 | 492 + 7 |
| Switcher | 768 | 768 |
| Pinned service allocation | 7,552 | 7,552 |
| Extra pool allocation | 0 | 0 |
| Banked prefix padding used | 8 | 8 |
| Previously free body bytes used | 22 | 22 |
| Reused backing reservation | 217 | 205 |
| Verified application bytes through FCFFh | 64,512 | 64,512 |

The three occupied subregions are **inside** the existing allocation. They include installation, restoration and saved bytes. The proof also extends the transient installation image. The test harness is separate from the production boot loader.

## How the space is obtained

The lower allocator has a 224-byte reservation at 1E00h. The integrated service requests one whole-pool allocation with ceiling 1E07h. The existing kernel checks that ceiling before inserting a seven-byte record. This leaves 217 bytes under the single-parent assumption. General MMS objects still use the dynamic tables. A second lower-level backing extent or an external user of these slots would invalidate this layout. See the generated resident BOOT, core ALLOC and [previous layout](../mmspack).

The banked image occupies 1E07h through 1EDFh on cpmsim or 1ED3h on RC. Both leave 1EE0h–1EFFh uncommitted. The prefix has four state bytes and a four-byte exit. The banked body has a 22-byte save routine before TEMPLATE, leaving one byte before cpmsim transfer preparation and 28 before the RC directory. The installer copies the packed extension after clearing the backing records. Its length assertion protects against assembler truncation.

The gateway saves FD10h–FD4Fh in addition to the original FD50h–FD7Fh. During a loan the common layout is

| Address | Use |
|---|---|
| FD10h–FD33h | 36-byte instrumented receiver |
| FD37h–FD47h | Count and 16 data bytes |
| FD48h–FD77h | 48-byte service stack, initial SP FD78h |
| FD78h–FD79h | RC IM 2 pointer for 78h |
| FDFFh–FE00h | Separately saved cpmsim pointer for FFh |

The 55 active bridge bytes exceed the prior 52-byte client layout by three bytes. The handler pushes AF again for queue addressing. Its maximum interrupted-stack use is eight bytes including PC, within the non-nested 16-byte allowance. The 22-byte validation stack is unchanged. After consuming the return address the exit switches to the banked stack before restoring the common bytes. The earlier full adversarial stack sweep was not repeated for this layout.

## Measurements

Six final boots include two deliberately corrupted comparison copies. Every boot passed all 15 service markers, RSX regression, WIDE, SHARE, reclamation, accounting, preservation and seven injected failure markers. BIG verified 64,512 bytes twice before WIDE on every boot. This tests full TPA availability with the service installed. The separate WIDE probe compares the 112-byte loan, FDFFh–FE00h, the former client workspace B000h–B2FFh and I on return from each of 27 marked operations. All 108 ordinary comparisons matched. Incrementing one byte of the saved reference per operation produced 54 expected mismatches in 54 controls. No I mismatches occurred. The test checks restoration at return, not every intermediate write.

| Burst start from marker | 640 T gap | 7,680 T gap | 73,720 T gap |
|---|---:|---:|---:|
| cpmsim 40,000 T | 32/32 | 32/32 | 32/32 |
| RC 40,000 T | 32/32 | 32/32 | 32/32 |
| RC 50 T | 14/32 | 32/32 | 32/32 |
| Earlier client-hosted RC 50 T | 24/32 | 32/32 | 32/32 |

Two 16-byte bursts per spacing approximate 115,200, 9,600 and 1,000 baud at 7.3728 MHz with ten bits per character. The same early RC FILL first read moved from 2,991 to 6,168 T after the marker. Saving the additional bytes and activating the overlay before EI extends the masked interval. Nine characters per fast burst were overwritten, confirmed by ACIA overrun counts. The late test reached a maximum of 130 T from send to RC read. Peaks in results.txt include only surviving bytes. cpmsim uses the synthetic timer and buffered host input. Its timing remains unchanged in the early RC experiment.

## Scope and risks

The driver still uses the prior test selection for public COPY/FILL requests in the A2h page, a known starting IM 1 and one known vector per profile. Its bounded queue drains through the measurement port before restoration. Normal console handoff, arbitrary vector sources, other page layouts, overlapping interrupts, abnormal exits, sustained input, hardware and the production loader need qualification. The cpmsim route is experimental. Ordinary polling remains available. Avoid treating the successful placement tests as approval for lossless serial operation.

Earlier trials exceeded the available uncommitted space or truncated a long assembler data directive. The latter caused the first mixed-service regression to fail. The final installer uses a length-checked binary splice. A preliminary fit consumed part of the 32-byte gap, motivating the split image. Client test branches were lengthened as checks grew.

## Repeat

Use the environment and previously built test simulators from mmscompareirq and mmscompactirq. Use fresh integration prefixes, a fresh SAFE log directory and unset optional trial flags. From tools/studies run

```sh
bash mmsirqfit/run.sh jp2
BADSNAP=1 bash mmsirqfit/run.sh jn2
EARLY=1 bash mmsirqfit/run.sh je2
python3 mmsirqfit/report.py
```

The reporter checks completed boots independently of the parallel launcher. Timing observations are emulator T-states. No physical board was exercised.
