# Application stack placement at the MMS gateway

26 December 2026. Isolated expanded cpmsim and RC2014 RomWBW emulator experiments based on [the guarded failure study](../mmspreserve/README.md). [Measured results](results.txt). No production or ROM changes.

## Mechanism

At F000h the earlier gateway wrote a synthetic return to RomWBW page 63 and consumed it on page 55. The experimental PATCH passes the original saved SP in alternate HL and redirects the switcher's temporary return to a common word at FFFCh on cpmsim or FD53h on RomWBW. The banked service saves FD20h–FD7Fh, uses that 96-byte interval as its stack and restores it with interrupts disabled. On ordinary exit the original SP is reinstated and the application mapping is restored before RET. This requires serialized calls, exclusive scratch and the specific linked switcher layouts. The two saved bytes of the application's CALL remain in place.

## Tests and boundaries

* The guest INFO sweep runs first from C000h and then from 2000h with disjoint blocks. It tests pre-CALL SP 0102h through FD00h inclusive, including odd addresses and split return words. At each position it checks status, the returned INFO word at +2 (256), exact SP and the bytes immediately outside the return word where inside the TPA. The sweep substitutes SESSIONX for the test-only owner byte B820h so that the stack can cross that address. It runs with DI. The two-byte minimum is a probe, not a general interrupt or application stack budget.
* Four full boots with IRQ and off builds exercised all 15 services, RSX paths, large transfers, accounting, preservation and injected faults. The PRES client starts at F000h. BIG verified 64,512 bytes through FCFFh twice per boot. The inherited cpmsim snapshot changes at FED6h and FF4Bh remain. These runs do not exercise every service at every SP.
* The preliminary 8102h MAP case passed on RomWBW and returned failure on cpmsim. The latter switches 0000h–8FFFh, so inspecting the original return address at 8100h while banked is invalid. See [mapped windows](../mmsmap/README.md). The final common trial rejects entry SP below 9100h before reading the continuation and accepts continuations at 9000h–FCFFh. The 256-byte margin is an engineering choice. Each focused guest required rejection at pre-CALL 0102h, 4001h, 8001h, 8002h, 8102h and 9101h, MAP and UNMAP success at 9102h, F000h and FD00h, and rejection of a CALL returning to 2003h with a high stack. Keep all live code, data and stack visible until UNMAP. The checks cannot validate later jumps or stack growth.
* Caller buffers and live frames must be disjoint. Further work includes worst-case stack depth and interrupt entry on the borrowed area, alternate-register lifetime, switcher layout changes, physical hardware and reducing mask time. Never infer transparent active mapping for arbitrary stacks.

## Costs

| Measurement | cpmsim | RomWBW |
|---|---:|---:|
| Bank 0 fixed bytes | 512 | 492 + 7 scratch |
| Linked helper bytes | 268 | 276 |
| Total pinned bytes | 7680 | 7680 |
| Additional banked reservation | 256 | 256 |
| Additional T-states over 47 bare IRQ-build operations | 196599 | 196599 |
| Sampled longest IRQ mask in T-states, previous → trial | 3676 → 7093 | 3269 → 7441 |

The switcher remains 768 bytes. The two 96-byte copies cost time on short calls. The timings compare the guarded baseline and this trial, including any changed interrupt scheduling.

## Reproduce

Use the parent study environment, fresh prefixes and an empty SAFE log directory. From tools/studies run the following.

```sh
unset QUICK SPGRID MAPGRID
LOGS=$SAFE/final bash mmsstack/run.sh final
SPGRID=1 bash mmsstack/probe.sh finalgrid
MAPGRID=1 bash mmsstack/probe.sh map4
LOGS=$SAFE/final python3 mmsstack/report.py final finalgrid map4
```
