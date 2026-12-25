# Q8.2 — Seven-byte records in independent tables

25 December 2026. Isolated BetterCP/M Banked 1.1 Z80 study. [Results and raw markers](RESULTS.md). [Parent study](../mmsind/README.md). No production change or public encoding.

## Record design

| Record | Byte 0 | Bytes 1–2 | Bytes 3–4 | Bytes 5–6 |
|---|---|---|---|---|
| Descriptor | Owner, zero when free | G32 low word | G32 high word | Head extent offset and page |
| Extent | Valid bytes in final unit of this run, 1–128, zero when free | Physical start unit | Run length in units | Next extent offset and page |

The entire serial fits inline. No separate per-object serial or size array is required. This differs from the approved separate-array implementation. Each page holds 18 records and two unused bytes. Both directories have 255 usable pages. A contiguous object needs one entry in each table. Fragmentation spends extra extent entries so the 4590 ceiling is conditional.

The head represents the logical last run. Every earlier run ends with 128 valid bytes. Logical length equals 128 times (total units minus one) plus the head's final byte count. QUERY computes this by following the links. Byte I/O first checks exact length and then resolves from the tail. The one-entry length cache in tuned uses the complete nonzero installation serial only after a successful owner and serial check. Any future operation that changes length while keeping a serial must invalidate it. No in-place resize is present in this lab.

## Comparison

* Base rebuilds mmsind bulk with 10-byte descriptors and eight-byte extents.
* Pack changes both records to seven bytes, retaining the previous sweep policy.
* Fast starts allocation searches at the earliest possibly free page and lowers the hints on deletion. It rotates a bit mask while consuming or releasing consecutive units. The descriptor and extent buffers stay authoritative across calls, writing back on eviction and at sweep completion. Creating a new page first flushes any previous dirty contents. Empty pages discard pending writes. The recent slot hint validates both owner and full serial.
* Tuned also remembers successful lookups, caches the last length, uses a mask table and shortens the single-unit and already-loaded extent paths. The bitmap masks occupy 1C80h–1C87h inside a spare half page in the storage bank.

The fixed slots still measure 512 bytes on cpmsim EXX and 492 plus seven scratch on RC2014. Common entry and borrowed overlay, 8 KiB bitmap, 1536-byte directories and four 128-byte buffers remain as in mmsind. The cpmsim linked section before the aligned helper grows from 06D4h to 0853h bytes, inside the unchanged 3072-byte reservation. The RC image grows from 1749 to 2132 bytes. Private scratch and cache fields are included. No additional pool reservation. The largest individual payload remains 65470 records (8380160 bytes).

| Same live workload | Base descriptor + extent pages | Seven-byte pages | Pool space saved |
|---|---:|---:|---:|
| 1024 contiguous objects | 86 + 64 | 57 + 57 | 4.5 KiB |
| 2880 contiguous objects | 240 + 180 | 160 + 160 | 12.5 KiB |
| 180 survivors, one per 16 initial objects | 180 + 180 | 160 + 160 | 5 KiB |

In the equal-size 2880-object workload the compact pool charge drops from 408 to 70.5 KiB after 2700 releases. This returns 337.5 KiB of payload. Each page still contains at least one survivor, so no metadata page becomes empty then. At 1024 objects metadata is 14.25 KiB plus the unchanged bitmap. The matched variable sizes occupy 576 KiB of payload.

## Verification and timing

Run in disposable tools/studies copies with the same expanded, instrumented emulator environment as mmsind and Python assertions enabled.

~~~bash
for v in cp rc; do
  for variant in base pack fast tuned; do
    bash mmsseven/test.sh "$v" "$variant" full
  done
done
~~~

Each run installs twice with COLD between cycles. BIG.COM exercises the 64512-byte TPA before the allocating client and between clients. The second client checks all 2880 logical lengths and final-byte patterns. The capacity test adds objects to the appropriate ceiling and checks refusal. Compact variants free an interior unit at capacity then attempt a two-run allocation with just one extent entry available. They check rollback, another live handle and replacement by a one-run object. The guest verifies all 180 mixed-owner survivor patterns. A separate case uses 36 alternating holes plus a final unit, testing 37 runs of a 4609-byte object, transfer, stale references and out-of-bounds access. The exact-fit and rollback tests near 8 MiB follow. Finally, run allocation-only phases with 1024 equal and variable sizes, followed by separate owner cleanup. Check changed lengths when recycling slots at 127, 128, 129, 65535, 65536 and 65537 bytes including final-byte readback and rejection at the exact end.

Markers 246–247 and 249–250 include the request loop and success checks, without data writes. Markers 247–248 and 250–251 time explicit FREEALL. Markers 230–232 include final-byte writes and serial checks, 233–234 include queries and reads, 235–236 and 241–242 measure mixed-owner release. The 244–245 interval includes rejected out-of-range operations, transfer and fragmented verification. Other markers retain parent meanings. Counts and timings are emulator evidence under DI and trusted owner fixtures. No I/O fault or interruption recovery, random-access benchmark, full-length transfer API, other omitted parent services, hardware, production integration or XSUB qualification. A cache writeback failure is outside the contract tested here.
