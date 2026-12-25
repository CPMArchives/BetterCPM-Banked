# On-demand owner accounting

25 December 2026. Isolated BetterCP/M Banked Z80 study on expanded cpmsim EXX and RC2014 RomWBW. [Measurements](RESULTS.md) · [Reporting baseline](../mmsreport/README.md). No production or ROM changes.

## What the experiment measures

For each active owner ID, count ordinary objects, rounded payload units, reservations and rounded reserved units. A transient reporting client zeros 1,024 bytes at C000h–C3FFh within its TPA. The private service adds to four-byte rows indexed by the seven-bit owner with bit 7 selecting the reservation half. Each row stores a little-endian object count and a little-endian count of 128-byte units. IDs 1–127 are exercised. The two unused rows remain zero. For presentation multiply each unit total by 128 using wide arithmetic. The largest charge in the fixed 8 MiB study is 65,470 units. No per-owner total persists. A public result must respect the approved 32-bit byte convention.

The scan shares FREEALL's descriptor traversal but uses a separate branch for live slots. It sums each extent chain through the existing cache-aware loaders. It leaves the QUERY length cache key and value untouched. Vacant descriptors are skipped. Internal zero is a private scan selector set after caller validation. No owner cleanup is performed by this selector. A scan can change cache residency and flush dirty pages during eviction. The lab uses caller-owned storage at a fixed address, a trusted owner fixture and interrupts disabled. It neither authorizes a public caller to inspect all owners nor exposes raw descriptors. No registry names or STAT display are implemented.

Ordinary payload and reservations are disjoint. Shared metadata remains in INFO. For example, 512 ordinary one-unit objects and 512 two-unit reservations use 65,536 and 131,072 bytes. The 64 bitmap units and 114 table pages cost another 22,784 bytes. The 8 MiB backing pool then has 8,169,216 free bytes. There is no arbitrary assignment of partially filled metadata pages to owners.

## Layout and policies

The prior service used 2,992 bytes before cp padding and 2,993 bytes on RC. To fit, move cold directory initialization, initial bitmap buffer clearing and mask generation to the disposable installer. Preserve page pointers across cache flushes and select the new page buffer and counter after flushing. This changes the lab installation order. Reinitialization requires the installer. No new permanent counters or expanded STAGE usage. The installer client still fits its 4 KiB file slot.

| Variant | Calls | cp bytes / spare | RC bytes / spare |
|---|---:|---:|---:|
| single | 1 | 2,997 / 17 | 2,998 / 74 |
| batch | 16 | 3,011 / 3 | 3,012 / 60 |
| page | 255 | 3,007 / 7 | 3,008 / 64 |

Batch uses pages 1–15 then fifteen blocks of sixteen through 255. Page visits every possible page even when empty. Both accumulate into the same temporary table. cp pads through the aligned helper in the original 3,072-byte banked reservation. Each run checks the fixed LIMIT symbol (512 bytes cp, 492 plus seven scratch RC), the ROM digest on RC and BIG.COM at 64,512 bytes through FCFFh twice per cycle. The 1 KiB used during reporting belongs to the transient utility. It does not lower the TPA boundary.

## Validation and controls

Three scan builds on each emulator, twice with COLD between, check 13 stable snapshots each, or 156 snapshots. Each compares INFO before and after with expected totals, checks every expected row, clears just those rows and verifies every other byte is zero. Guard bytes surround the table. Cases cover transfer and stale reference refusal, FREE, FREEALL, a full-size reservation, table exhaustion, fragmentation across 37 runs, and mixed accounting. Two regression builds on each emulator repeat 19 parent MAXALLOC boundaries twice, or 152 comparisons. The additional batch client verifies all 127 IDs simultaneously with an ordinary and a reserved object for each on both emulators, twice.

The additional client also deliberately transfers an object from ID 1 to ID 2 after reading its descriptor in the first batch. Both INFO snapshots agree. The accumulated table still reports ID 1, while a new scan correctly reports ID 2. The control passes only on observing both the stale result and the correction. Disallow owner and allocation changes for the complete report or implement a tested consistency mechanism before relying on sliced results. No automatic detection or retry is implemented. A single serialized call avoids this between-call exposure. The observed latency of long calls requires separate interrupt qualification. A page limit alone cannot bound a long extent chain.

During development the initial shared loop fell through past the last descriptor. An early paged build also exceeded the cp limit. Both were corrected before qualification. A first batch client advanced one page per request, double-counting overlapping slices. The matched client now advances to the next batch boundary. The checker verifies exact request counts and repeated timings. The final results cover the corrected runs.

No qualification of hardware, IRQ or NMI behavior, media errors, corrupt chains, reentry, arbitrary caller buffers, admin authorization, user interface, installer coexistence or production timing. Scan failure must discard partial results. The lab allows no intervening changes except in the explicit control. Durations include marker overhead at a hypothetical 7.372 MHz. Time between calls was measured under DI. No responsiveness guarantee follows.

## Reproduction

Use a disposable tools/studies copy in the parent instrumented environment with LAB, REPO, KIT, assembler PATH and PYTHONPATH. Keep assertions enabled. Choose fresh run suffixes. The report script verifies the raw traces and emits the paired timings.

~~~bash
set -e
for v in cp rc; do
  for x in single page regression batreg; do
    bash mmsowners/test.sh "$v" "$x" d
  done
  for x in batch control; do
    bash mmsowners/test.sh "$v" "$x" e
  done
done
python3 mmsowners/report.py d e >mmsowners/RESULTS.md
~~~
