# Reducing MMS stack overhead and interrupt masking

26 December 2026. Disposable expanded cpmsim and RC2014 RomWBW images. Unmodified firmware. The [prior stack placement study](../mmsstack/README.md) supplies the comparison at commit 8195c84ddad8775c34ce296df40c898336b6c4e6. No production build changes.

## Findings

Each row gives cpmsim then RomWBW. IRQ builds use the same private IM 2 handler and request interval of 8,192 T-states. Mask duration is the longest sampled disabled interval during the 27 marked COPY/FILL operations, including rejected requests. Delay is measured from interrupt due time to the guest acknowledgment marker. These are separate observations. The bare 47-operation measurement uses a different client exercising all 15 services. Each timing is in Z80 T-states.

| Variant | Longest mask | Maximum acknowledgment delay | Bare 47 operations | Pinned bytes |
|---|---:|---:|---:|---:|
| [Previous 96-byte loan](../mmsstack/results.txt) | 7093 / 7441 | 3720 / 2203 | 15938020 / 15539971 | 7680 |
| [48-byte live save](short.txt) | 5067 / 5415 | 3720 / 177 | 15842780 / 15444731 | 7552 |
| [Restore installation copy](cache.txt) | 4026 / 4374 | 3720 / 650 | 15793853 / 15395804 | 7552 |
| [Validate first, LDIR](live.txt) | 3676 / 3196 | 3720 / 197 | 15843720 / 15445671 | 7552 |
| [Validate first, existing FAST128](fast.txt) | 3676 / 3196 | 3720 / 131 | 15835918 / 15437869 | 7552 |

All new rows include the private return correction. The comparison with the old control includes its effect. The last row saves 102,102 T-states per 47 calls on both targets, about 0.65% of this mixed workload. Invalid selector cost fell from 6146 / 6501 to 1919 / 2256. Acknowledgment timing depends on arrival phase. The measured cpmsim maximum delay did not improve. The pre-stack guarded [failure study](../mmspreserve/results.txt) measured masks of 3676 / 3269.

## Correction and implementation

The original ENDCALL executed POP HL even on public paths that had jumped into the dispatcher. Starting at FD80h it advanced SP to FD82h. The following PUSH AF wrote FD80h–FD81h, outside the saved region. The pair-only INFO control failed on both platforms. Earlier snapshot checks did not detect this. Only the private path now pops the private return. The corrected fast guest compares FD4Eh–FD81h around INFO, including both sides of the 48 bytes. See [diagnostics](depth.txt).

The fast variant uses a private 16-byte banked stack during decoding. A request rejected there returns directly, preserving carry through REGS. Before dispatch, save FD50h–FD7Fh to the adjacent 48-byte banked backup, then set SP to FD80h. This keeps the stack visible across other bank changes. Restore after switching SP back to the banked area. FAST128 copies four bytes per loop using BC and is used with 48 here. It must never be called with a nonmultiple of four. The original interrupt enable condition remains limited to the studied bulk client. Moving validation ahead of the copy means the eligible bulk path can accept interrupts during the save. No new interrupt enable point was added.

The earlier preliminary 30-byte observation did not bound all paths. Separate instrumented builds filled both areas with A5h and measured changed bytes on dispatched calls at restoration. Both platforms reached 10 of 16 and 34 of 48 bytes, including the fault suite. Markers 246 and 247 precede a new depth plus 201. A matching byte can hide a write. The probe changes execution phase and does not cover every early refusal or every possible interrupt. A preliminary layout placing SP at the end of the save destination was discarded because an interrupt could overwrite the saved bytes. The final two regions are disjoint.

The installation-copy variant is faster in aggregate but could overwrite subsequent switcher changes. Prefer the fast live variant provisionally. Its helper occupies 247 / 255 bytes of two 128-byte units. A single additional byte fits on RomWBW before another unit is needed. The 512 / 499 fixed bytes, 768-byte switcher, XSUB, 63 KiB TPA and mapping restrictions are unchanged.

## Qualification boundary

Four full boots per new row with IRQ and off variants. Checks include 15 services, RSX paths, seven injected errors per PRES suite, 1,748,576 bytes compared per wide suite, and two BIG passes through FCFFh per boot. The fast and late variants also passed the inherited 64,511-position INFO sweeps per target and the focused MAP cases. The sweep substitutes the fixed session identity and runs with DI. The cpmsim snapshot differences at FED6h and FF4Bh persist. No exhaustive all-service placement, worst-case stack proof, production ISR, nested interrupts, NMI, reentry, real serial traffic or hardware qualification is claimed.

## Reproduction

Use the parent mmsstack environment from tools/studies with fresh prefixes and SAFE. The pair control is expected to fail the normal PRES assertion. Confirm the failure signature with depth.py. The report scripts check guest results independently of the background launchers.

```sh
unset QUICK SPGRID MAPGRID WATER EDGE PAIR
export TAIL=256
for mode in short cache late fast; do
  case "$mode" in
    late) tag=live ;;
    fast) tag=fst ;;
    *) tag=$mode ;;
  esac
  MODE=$mode LOGS=$SAFE/$tag bash mmslatency/run.sh "$tag"
done
for row in "late lg lm" "fast fg fm"; do
  set -- $row
  MODE=$1 SPGRID=1 bash mmslatency/probe.sh "$2"
  MODE=$1 EDGE=1 MAPGRID=1 bash mmslatency/probe.sh "$3"
done
for args in short cache "live lg lm" "fst fg fm"; do
  set -- $args
  LOGS=$SAFE/$1 python3 mmslatency/report.py "$@"
done
TAIL=384 MODE=control EDGE=1 PAIR=1 bash mmslatency/probe.sh pair
TAIL=384 MODE=fast WATER=165 LOGS=$SAFE/wtr bash mmslatency/run.sh wtr
python3 mmslatency/depth.py pair wtr
```
