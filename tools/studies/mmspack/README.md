# MMS storage bank · Recovering contiguous service space

26 December 2026 · [Measurements and checks](results.txt) · [Control](../mmspacket/README.md)

The private Z80 study keeps the bank allocation at 0200h–1FFFh (7,680 bytes) on both expanded profiles. The recovered space is available for service code or data inside that reservation. No memory is returned to the general pool. No ROM or production edits.

| Layout | cpmsim gap | RomWBW gap | Additional bytes each | Use of 1F00h | Use of 1EE0h–1EFFh |
|---|---:|---:|---:|---|---|
| Prior unaligned workspace | 0 | 27 | 0 | Unused in current fixture | None |
| Fallback | 279 | 306 | 279 | None | None |
| Maximum tested | 535 | 562 | 535 | Bitmap | First 8 bytes |
| Preserve reserved gap | 527 | 554 | 527 | Bitmap | None |

**Prefer the last layout pending ownership qualification.** It provides a common 527-byte growth budget and retains the uncommitted 32 bytes from the [earlier placement agreement](../../../specifications/MMS-Q6-ACCESS.md). The eight additional bytes in the maximum trial would require changing that agreement. If 1F00h cannot be reassigned, use the fallback. The figures are measured results for three designs, not a theoretical upper bound.

## How the preferred layout fits

The old 1A00h–1FFFh reservation was 1,536 bytes. Descriptor, extent, bitmap, data, overlap and switcher buffers consume six 128-byte records. A 224-byte backing reservation remains intact. The revised tail needs 992 bytes plus 32 bytes left uncommitted. Its eight bit masks move into the service image. Moving the six directory pages up together therefore releases 512 bytes without narrowing their indices. Separating 27 bytes of persistent variables from the 100 temporary bytes saves 27 more. Explicit addressing adds four bytes and the mask table adds eight. Net gain is 512 + 27 − 4 − 8 = 527.

| Region | Preferred placement |
|---|---|
| FDF and prefix | 0200h–03FFh |
| Temporary workspace | 0423h–0486h |
| Separate persistent scalar area | 0487h–04A2h, 27 of 28 bytes used |
| Unchanged private dispatch entry | 04A3h |
| cpmsim growth interval | 13A9h–15B7h |
| cpmsim 72-byte helper | 15B8h–15FFh |
| RomWBW growth interval | 13D6h–15FFh |
| Descriptor directory | 1600h–18FFh |
| Extent directory | 1900h–1BFFh |
| Transfer buffer | 1C00h–1C7Fh |
| Descriptor cache | 1C80h–1CFFh |
| Extent cache | 1D00h–1D7Fh |
| COPY and RESIZE staging | 1D80h–1DFFh |
| Backing reservation | 1E00h–1EDFh |
| Uncommitted | 1EE0h–1EFFh |
| Bitmap cache | 1F00h–1F7Fh |
| Switcher shadow | 1F80h–1FFFh |

The two growth intervals belong to different platforms. Do not sum them or add the unused prefix bytes (one on cpmsim, six on RomWBW), the spare scalar byte or the reserved 32 bytes. On cpmsim the installer pads through the helper, increasing the disposable image by 512 bytes. The padding can be replaced with code.

The fallback uses 1500h–1AFFh for directories, 1B00h and 1B80h for bitmap and descriptor caches, 1C00h and 1C80h for extent cache and masks, and 1D00h for the data buffer. The two earlier trials still express the permanent tail as offsets 100–126 in the old STAGE allocation. The preferred build declares separate symbols and sizes. No path may clear all 128 bytes as temporary storage after initialization.

## Conflicts and test limits

The older Q6 map assigned COPY to 1F00h. The current [integrated fixture](../mmsintegrate/README.md) uses 1D80h. The [deferred undo journal](../mmsrecover/README.md) also used 1F00h. Do not combine either older placement with the preferred bitmap. Controlled-exit cleanup and dirty cache flushing remain enabled. Reconcile the map centrally before production adoption. The low byte of the extent cache base stays zero to preserve linked record offsets. Both metadata directories retain their original six pages in total.

The monitor counts storage-bank reads and writes via the existing emulator audit hooks. It arms at the first 202 marker after initialization, disarms at the 204 boot marker and re-arms after a new installation. Listings determine the expected interval, and the report checks that it matches the monitor. The audit excludes installation and early boot, including writes of installer padding. It covers the executed paths only. Early builds measured the service gap and 1F00h. The revised build also counts accesses to the 32-byte gap. A nonzero 1F00h count in both two-page layouts provides a live control. No test establishes exclusive ownership on other storage, firmware, interrupt or hardware paths.

## Measurements and reproduction

The integrated runs exercise the 15-service fixture, controlled exits, mapped release, XSUB, 20 format trials, four image comparisons and four 64,512-byte checks across two cold sessions per profile. Separate probes cover every payload byte in both directions, 257 packet placements and 576 synthetic interrupts per profile and layout. The paired transfer comparison covers seven 4 KiB starts and two larger transfers. FREEALL controls are paired first-cycle marker intervals 243, 245 and 247 from the prior packet run. These count T-states including markers. No host wall-clock performance claim is made.

Follow the [packet environment](../mmspacket/README.md) through burstirq. From tools/studies with assertions enabled and fresh prefixes, run the following. The report compares service inputs across all four modes. The original payload timing probes used the parent fdfbin monitor. Reproduction uses the extended monitor, which adds host counters without charging guest instructions.

```sh
set -e
bash mmspack/make.sh packguard
for layout in fallback maximum preserved
do
  export PAGES=2 PRESERVE=0
  if [ "$layout" = fallback ];then PAGES=1;fi
  if [ "$layout" = preserved ];then PRESERVE=1;fi
  for v in cp rc
  do
    for m in full probe sweep irq
    do
      N=$layout$m bash mmspack/test.sh "$v" "$m"
    done
  done
  python3 mmspack/report.py "$layout" "${layout}full" "${layout}probe" "${layout}sweep" "${layout}irq"
done
```

Run names and listing hashes with tool-generated headers may vary. Selected build and regression lines follow the reports.

During the final RomWBW preserved run the wrapper was edited while Bash was reading it. The guest completed and emitted PASS before a shell parse error interrupted the post-check. The final script passed bash -n. The same final check was invoked separately on the saved logs and passed. An earlier independent run of that service also passed the integrated check.
