# Q10.4.3 · Public INFO on automatically sized MMS

26 December 2026 · BetterCP/M Banked 1.1 · [Checked results](results.txt) · [Z80 generator](build.py) · [Parent](../mmsautosize/README.md)

## Result

Both forms passed all 16 disposable boots in the combined matrix. Each form ran on expanded cpmsim and emulated RC2014 with unchanged RomWBW, with synthetic interrupt delivery enabled and disabled, and with the native and enlarged service tails. Both retain 512 fixed bytes on cpmsim and 499 on RC including scratch, the existing 768-byte switcher and 64,512-byte TPA. BIG ran twice per boot.

Recommend C for owner review. It separates the cost of installing MMS from the tables that grow during use. B retains more internal margin and suffices if only the sum matters. The tested 17-byte implementation difference is not a minimum. No production change.

## Tested block layouts

Offsets are decimal and zero based. Numeric fields are little-endian. Only the header is input. Each build accepts its own INFO length.

|Offset B|Offset C|Bytes|Field|
|---:|---:|---:|---|
|0|0|1|Total length 30 or 34|
|1|1|1|INFO operation, trial 10|
|2|2|2|Interface version, trial 0100h|
|4|4|2|Optional extensions, zero|
|6|6|2|Live objects including reservations|
|8|8|1|Backend, trial 1 cp or 2 RC|
|9|9|1|Allocation unit, 128 bytes|
|10|10|4|Managed pool|
|14|14|4|Free|
|18|18|4|B combined overhead or C metadata alone|
|—|22|4|C pinned service bytes|
|22|26|4|Rounded RESERVE objects|
|26|30|4|Other rounded payload|

The 15 mandatory services require no capability bits. The two builds use the same trial numbers for comparison only. Select one contract before publishing a version. The combined overhead includes only costs inside the pool. The fixed kernel and switcher are outside it. With C, add free, metadata, pinned services, reservations and ordinary payload once each to obtain managed bytes.

## Measured costs

Interrupt-enabled results in T-states for one INFO through CALL 5. The markers include the same call instrumentation, excluding client setup and result conversion.

|Measurement|B cp|C cp|B RC|C RC|
|---|---:|---:|---:|---:|
|Bare INFO|10,886|11,108|11,091|11,313|
|Through preserving forwarder|12,872|13,094|13,794|14,016|
|Contiguous service margin in bytes|41|24|68|51|

C added 222 T-states per marked INFO in all four RSX phases, including after unloading. All other 46 marked calls per phase and all 27 bulk rows through acknowledgment count matched pairwise. Individual acknowledgment delays can differ. No real interrupt-driver qualification follows. Both layouts pinned 7,424 bytes in the native image and 8,448 with the 1,025-byte sentinel tail. Future growth could cross boundaries at different times.

## Accounting and compatibility checks

The ACCT guest uses an unaligned request crossing a page at A4FBh. It compares every byte and checks adjacent guards. Eight snapshots per boot cover empty, a 129-byte allocation, a further 257-byte reservation, 18 and 19 live objects, release of the reservation, 257 live ordinary objects and FREEALL. At 19 objects the two new table pages add 256 metadata bytes. The reservation charges 384 bytes separately. At 257 objects metadata is 12,032 bytes and ordinary payload is 33,024. Cleanup restores the initial totals. At startup the empty 8 MiB pool has 8,192 bytes of bitmap and 7,424 bytes of pinned service charge for the native build. Enlarging the image changes only the pinned contribution and free space.

Four additional refusal probes per boot cover legacy length 29, the other candidate length, 0 and 255. The guest checks the header and following sentinel bytes on rejection. The inherited suite also checks 33 invalid layouts, 15 services, mapped release, input preservation, forwarding, wide counts, shared-window contents and physical guards. The three existing cpmsim common-area snapshot differences persisted. RC showed none. A preliminary mixed client read the live count from the previous position and failed. Moving that read to offset 6 restored the check. Neither layout supports the earlier private encoding.

## Reproduce

Use the parent setup with fresh prefixes and assertions enabled. Run from tools/studies.

~~~sh
set -eu
export SCAN=0 VARIANT=fast FRAG=0
for a in B C
do
  INFO=$a TAIL=0 LOGS="$SAFE/i2$a" bash mmsinfo/run.sh "i2$a"
  INFO=$a TAIL=1025 LOGS="$SAFE/i3$a" bash mmsinfo/run.sh "i3$a"
done
LOGS="$SAFE" python3 mmsinfo/report.py i2 i3
~~~

Require the final PASS. The launcher alone does not establish success. These fixtures use a preassigned slot, transient initialization, test owner identity and synthetic 8 MiB backing. Stock memory grants, actual hardware, variable pool geometry and production versions remain open.
