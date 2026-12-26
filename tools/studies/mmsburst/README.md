# Q10.5 follow-up · Faster banked payloads and interrupt latency

26 December 2026 · [Results](results.txt) · [Original controls and payload restrictions](../mmsbuffers/README.md)

The same assembled service inputs passed the integrated suite, ordinary probes and synthetic interrupt probes on expanded cpmsim and RC2014 RomWBW. The changes are isolated to the study. No production entry, disk image or ROM was changed.

## Transfer path

The [chunk routine](chunk.mac) uses bytes 64–191 of the already excluded high request page as disposable workspace for low chunks of up to 128 bytes. WRITE copies application data there before returning to the storage bank and copying into XBUF. READ reverses the sequence. Each leg uses LDIR. One application mapping per chunk replaces repeated per-byte changes. Continuously visible chunks retain direct LDIR. The packet page must be writable and exclusive. Scratch contents can remain after return. No extra page is reserved.

The first version exceeded the cpmsim helper boundary by eight bytes. The 14-byte installer now follows the mover template within the same 80-byte reservation beside FDF. The generated prefix diagnostic counts only through ENDMOVE. Including the installer gives 67 and 74 bytes. The mover temporarily occupies 9 or 16 bytes of existing switcher workspace respectively.

| Budget in bytes | cpmsim | RomWBW |
|---|---:|---:|
| Fixed MMS including scratch | 512 | 499 (492 plus 7) |
| Switcher | 768 | 768 |
| Separate XSUB | 510 | 510 |
| Storage reservation | 7680 | 7680 |
| Service end exclusive | 13B6h | 13D7h |
| Gap to fixed helper or next region | 2 | 41 |
| TPA | 64512 | 64512 |

The ordinary 4096-byte comparison uses the same marker pair, object offset 65533 and local start 3FFFh as the parent. Direct B001h results were unchanged. Gains vary with alignment and how much of the buffer needs switching. The integrated suite covers all 15 services, mapped release, scripted XSUB, format mapping and image comparisons. The parent two-program probe verifies every payload address in each direction across two placements, including rejection and boundary cases.

## Interrupt experiment

The ordinary control enters with interrupts disabled for the entire call. The [opt-in test client](irq.py) uses a private IM 2 vector in common application memory, a high stack and the existing gate at +3 after loading the storage selector. Only the test READ and WRITE path opts in. The handler preserves AF, emits a marker and returns with EI and RETI. It never enters MMS or accesses banked data. The client returns to DI and restores I and the lab IM 1 convention before BDOS. The caller checks canaries at packet offsets 63 and 192. An initial client inserted the ISR in the WRITE fall-through path. The 113 T-state WRITE trace and failed readback exposed the missing branch. The corrected client jumps over the ISR.

The existing cpmsim backend masks its 128-byte stack-based copy until SP is restored. RomWBW uses LDIR with a normal stack. No new interrupt code lives permanently in the switcher. The [monitor](timer.c) schedules 32 requests at 8192 T-state intervals from the start of each of 18 measured calls per platform. This samples the early part of long calls. The delay runs from the scheduled time through the guest acknowledgment OUT, including emulator scheduling. The longest masked span uses instruction-boundary samples throughout each marked interval from the last open sample to the last blocked sample. It includes client and handler activity, EI deferral and marker boundaries. It is an estimate with instruction granularity. Delay and mask duration are different measurements.

All 576 requests per platform were acknowledged before the next deadline. These are observed results for a short synthetic handler. Production firmware, serial reception, other handlers, nested calls, NMI during stack redirection and hardware remain unqualified. An ISR must preserve the registers it uses, including alternate registers if touched, avoid the borrowed workspace and leave mapping unchanged. The exclusive test caller does not enforce a global lock. Do not enable interrupts indiscriminately in the normal gateway.

## Reproduce

Prepare the [parent environment](../mmsbuffers/README.md) including fdfbin. From tools/studies use fresh names and enable Python assertions.

```sh
set -e
bash mmsburst/make.sh burstirq
for v in cp rc
do
  N=bst3 bash mmsburst/test.sh "$v" full
  N=bst2 bash mmsburst/test.sh "$v" probe
  N=bst8 bash mmsburst/test.sh "$v" irq
done
python3 mmsburst/report.py bst3 bst2 bst8
```

Selected regression and simulator identification lines follow the report. The ordinary runs use the parent simulators. The IRQ build adds only test measurement and stimulus to disposable simulator copies. The report checks matching service sources, generated FDF bytes, logs, deadlines and timing traces.
