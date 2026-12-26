# Interrupt timing at the two MMS stacks

26 December 2026. Isolated expanded cpmsim and RC2014 RomWBW emulators, unchanged ROM. Starting point [validation-first FAST128 trial](../mmslatency/README.md) at ca66f3c30d7ca070e467a2585983b1d1064ee20c. [Targeted results](results.txt) and [periodic regressions](periodic.txt).

## Result

The provisional stack fits the original private IM 2 handler. A larger handler can overwrite the end of the switcher backup. Both targets gave these results. Counts include the automatic two-byte PC push and all guest register pushes up to the acknowledgment. Depth here is measured at injected interrupts only.

| Validation capacity | Interrupt bytes | Validation depth | Common depth of 48 | Switcher comparison |
|---:|---:|---:|---:|---|
| 16 | 4 | 6 | 28 | Pass |
| 16 | 14 | 16 | 38 | Pass, no validation margin |
| 16 | 16 | 18 | 40 | Changed on first FILL and first COPY |
| 22 | 16 | 18 | 40 | Pass |
| 22 | 20 | 22 | 44 | Pass, no validation margin |
| 22 | 22 | 24 | 46 | Changed on first FILL and first COPY |

The earlier 10- and 34-byte watermarks included masked execution. The deepest pre-interrupt uses reached here were two and 24 bytes. FAST128 has a live two-byte return at RET with the 48-byte backup already written. A 16-byte frame reaches two bytes into that backup on the original build. In each failing trial the payload regression still passed. The guest compared FD4Eh–FD81h around each marked call, logged a mismatch and restored its reference on mismatch so later tests could continue. The comparison establishes a changed interval. The two-byte overlap is derived from SP and the linked layout.

## Experimental change

[room.py](room.py) replaces two pairs of comparisons with eight-bit subtraction and unsigned range comparisons. For each possible high byte the generator checks equivalence for both lower bounds and the exclusive FDh upper bound. This saves three code bytes per check. The 48-byte backup starts six bytes earlier, leaving 22 bytes for validation with the same stack top. Neither the 48-byte common loan nor the switcher grows. The old MAP visibility and growth requirements remain.

Proposed working budget for this design is at most 16 total stack bytes per non-nested maskable interrupt. It leaves four validation and eight common bytes at the observed interrupt points. Include all calls and local stack use. The 20-byte pass has no validation margin. Do not infer worst-case safety for arbitrary handlers, future enabled paths, nesting, NMI, direct device traffic or physical hardware.

## Coverage and controls

* The test emulators request a real maskable interrupt at the first eligible encounter of each distinct (COPY or FILL, PC, SP) during 27 marked bulk operations. The hooks respect DI and the instruction following EI. The CPU pushes the interrupted PC. The guest IM 2 handler saves registers, signals port 115 at maximum depth, restores them and executes EI and RETI. Synthetic larger frames use additional pushes including repeated register pairs. No MMS stack pointer is changed by the monitor.
* Each enabled trial acknowledged 1,295 requests on cpmsim and 1,337 on RomWBW. The checker requires the copy-loop RET, both sides of the common-stack load and the instruction disabling interrupts at ENDCALL for both operations. Interrupt-disabled controls received zero. PC and SP do not identify every loop iteration, bank or data state. The monitor targets the two stack ranges and rejects unexpected enabled positions. It does not simulate an interrupt pending throughout each masked interval.
* The targeted checker verifies frame deltas, no outstanding requests, 15 service markers, preservation fault markers, both 64,512-byte application runs, and comparison outcomes. Negative controls count as failures of preservation even when the outer launcher passes. The larger stack also passed 64,511 INFO placements per emulator and the focused mapping tests. Those probes were run separately.
* The original periodic harness reran four full builds with the revised layout. Longest sampled masks stayed at 3,676 / 3,196 T-states. Acknowledgment delays were 3,720 / 130. Fixed MMS use remained 512 / 499 bytes including seven RomWBW scratch bytes. Helper sizes stayed 247 / 255 bytes, reservation 7,552 bytes and TPA 63 KiB. Inherited cpmsim differences at FED6h and FF4Bh remain. Targeted injection timings are not used for performance estimates.

## Reproduction

Use the parent environment from tools/studies with SAFE pointing to a fresh directory and KIT to the EmulatorKit checkout at b145b9003d94af73f92cca7f73c0ab1c6be6951d. The build uses a disposable copy of the widebin sources and the kit archive. The checker reads generated logs, so use fresh prefixes. The parent's parallel launchers alone cannot certify success.

```sh
unset QUICK SPGRID MAPGRID WATER EDGE PAIR ROOM PROFILES
bash mmsirqstack/build.sh
PROFILES='irq off' bash mmsirqstack/run.sh ia4 4
for n in 14 16; do bash mmsirqstack/run.sh ia$n $n; done
for n in 16 20 22; do ROOM=1 bash mmsirqstack/run.sh ib$n $n; done
bash mmsirqstack/placement.sh irplace
python3 mmsirqstack/report.py
bash mmsirqstack/periodic.sh iper
LOGS=$SAFE/iper python3 mmslatency/report.py iper irplaceSPGRID irplaceMAPGRID
```
