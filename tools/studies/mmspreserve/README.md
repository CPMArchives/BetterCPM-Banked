# Q10.4.4 — Failure returns from directly processed MMS calls

26 December 2026 · isolated BetterCP/M Banked study · expanded cpmsim and RC2014 RomWBW emulators

**Finding.** The guarded implementation returned an error with caller input and result fields unchanged in the tested failures. The original implementation missed a metadata error. A separate RomWBW stack placement failure prevents unconditional qualification. See [results](results.txt) and [stack trace excerpts](stack.txt).

## Contract and test boundary

Start from the [INFO study](../mmsinfo/README.md), Option C (34-byte INFO), direct processing, autosized reservation, fast bulk transfers and the existing 768-byte switcher. Build disposable images and use the existing ROM. No production patch. All main trials use SP=B000h. PRES runs inside the guest through the public interface.

* For each of the 14 block services, try both adjacent incorrect lengths and an invalid owner fixture. Exercise zero handles or sizes for 11 selectors, invalid ranges for seven, overlapping buffer and request, and invalid destination ownership where applicable. See [the exact guest generator](client.py).
* The unaligned workspace begins at A4F9h. A 194-byte test-client snapshot includes both neighboring guards. Compare after return. For late READ and WRITE faults allow scratch at offsets 64 through 191 to change and compare the public region and boundary guards. The snapshot never participates in service execution. This detects final differences only.
* UNMAP takes no block. Reject inactive release, then reject a nonzero DE while mapped, compare against the state after MAP and retry a valid release. There is no fifteenth result block.
* After the ordinary suite, temporarily redirect guest RREC/WREC entries to client fault hooks. Inject carry on selected accesses. Check 12 phase markers (205) and seven injections (206) per PRES run. Restore hooks on the normal test exit. This models reported record errors, without simulating arbitrary media corruption.
* Fault the second bitmap read during MAXALLOC and later record accesses during READ, WRITE, FILL, backward overlapping COPY and RESIZE. The first 128 bytes of READ, WRITE and FILL and the last 128 destination bytes of backward COPY already changed. The original first 256 bytes remained readable after the RESIZE case. Field preservation does not imply rollback or safe replay.
* End each boot with one metadata fault. DW is descriptor write on ALLOC 19, EW extent write on ALLOC, BR/BW bitmap read/write on RESERVE, DR descriptor read on QUERY and ER extent read on FREEALL. Each guarded terminal case also checks that INFO is refused.

## Control and experimental change

In all four DW controls a failed eviction of a dirty descriptor page was followed by success and a changed first word of the returned handle (PRES MASKED). The page change ignored the failed write and cleared the dirty state. Checking only calls already returning errors would miss this.

[The guard](build.py) checkpoints SP at public dispatch and checks descriptor, extent and bitmap record transfers. On failure it disables interrupts, latches a fault for public calls, restores SP and takes the error exit before result publication. Subsequent public calls are refused. Payload faults keep the ordinary return path. No general staging area is introduced. Delaying publication alone would still miss an ignored error.

This assumes serialized public entry. The stop policy trades availability for avoiding continued use of uncertain metadata, even on read errors. Only INFO was tried after the terminal fault. Reinitialization, private startup, abandoned mapping recovery, rollback, recursive entry and physical hardware remain unqualified. Service recovery policy remains open.

## Measurements

Four control and four guarded full boots cover IRQ and off variants on each target. All eight ran the 64,512-byte application twice through FCFFh. All four guarded full boots and all ten additional focused IRQ boots reported PRES OK. These are observations for the tested cases. The inherited cpmsim snapshot differences at FED6h, FF0Bh and FF4Bh remain visible in the results.

| Measurement | cpmsim | RomWBW |
|---|---:|---:|
| Fixed bytes unchanged | 512 | 492 + 7 scratch = 499 |
| Banked helper bytes before → after | 68 → 95 | 76 → 103 |
| IRQ body spare bytes before → after | 24 → 14 | 51 → 41 |
| Pinned bytes unchanged | 7,424 | 7,424 |
| Extra T-states for 47 operations | 10,732 | 10,732 |
| Extra T-states for 1 MiB COPY | 44 | 44 |
| Sampled longest IRQ mask in T-states | 3,676 → 3,676 | 3,245 → 3,269 |

The body grew ten bytes and the helper grew 27. Both fit the prior reservation.

## Separate stack probe

Repeat with HIGHSP=1 and initial SP=F000h. cpmsim passed. RomWBW stopped before the first malformed ALLOC returned. The same symptom appeared without the guard. In a diagnostic emulator run the [selected instruction fetches](stack.txt) show hex PC, opcode and SP followed by four decimal page registers. The study gateway PATCH reads the saved SP at FBFDh and places FD8Ch at EFF8h–EFF9h with upper page 63 selected (13EDh–13F6h). FD90h remaps to 55. RET at FD93h reads from page 55 and reaches 5421h, eventually HALT at E86Bh. The B000h case uses the unchanged page 62. Investigate the study gateway before extending the result to arbitrary caller stacks. The application-size test alone cannot establish this property.

## Reproduction

Use the parent study environment with expanded emulators, writable disposable build directories, REPO set and SAFE pointing to a fresh log directory. From tools/studies use unused run prefixes. The report checks guest outcomes since the outer ABI banner alone also permits the expected control failure.

```sh
unset QUICK HIGHSP
export FAULT=DW
GUARD=0 LOGS=$SAFE/p2 bash mmspreserve/run.sh p2
GUARD=1 LOGS=$SAFE/p3 bash mmspreserve/run.sh p3
LOGS=$SAFE/p4 bash mmspreserve/extra.sh p4
LOGS=$SAFE python3 mmspreserve/report.py p2 p3 p4
# Optional independent stack probes. The rc run is expected to stop.
N=p5cp GUARD=1 QUICK=1 HIGHSP=1 INFO=C bash mmspreserve/test.sh cp irq
N=p5rc GUARD=1 QUICK=1 HIGHSP=1 INFO=C bash mmspreserve/test.sh rc irq
```
