# Q7.6 — When can a stale handle refer to a new object?

[Per-slot B](B.md) · [Global E](E.md) · [Untagged control](bare.md) · [Dynamic descriptor baseline](../mmsobjects/README.md)

Both variants return a slot byte and an eight-bit generation. The high bit of the owner field holds the reservation flag, so the seven-byte descriptor can hold the current generation without reducing object capacity. The private client stores returned tags in AC01h–ACFFh for convenience. This 255-byte test fixture is in the transient program and is rebuilt after BIG. Applications could simply retain the two bytes of each handle. The fixture is separate from B's persistent table in the service bank.

## Space

| Profile | Fixed bytes | Untagged service | B service | B free | E service | E free |
|---|---:|---:|---:|---:|---:|---:|
| cpmsim EXX | 512 | 1,626 | 1,990 | 58 | 1,732 | 316 |
| cpmsim DMA | 512 | 1,625 | 1,989 | 59 | 1,731 | 317 |
| RC2014 RomWBW | 499 | 1,586 | 1,950 | 98 | 1,692 | 356 |

Free means contiguous bytes left in the 2,048-byte service region. B adds 364 bytes including 255 history bytes. E adds 106 including one counter. The difference includes four bytes of addressing code. Neither increases the fixed allocation. All three profiles retain 64,512 bytes from 0100h through FCFFh outside MAP. The experimental placement still displaces XSUB.

## Cost per operation

Additional guest T-states over the untagged control were identical across profiles. The intervals include the test wrapper, call and return checks. They exclude the closing marker. They measure the specific workloads below, without host delays.

| Workload | B | E |
|---|---:|---:|
| ALLOC 128 bytes | 341 | 319 |
| QUERY | 837 | 837 |
| FILL one byte | 801 | 801 |
| READ one byte | 801 | 801 |
| TRANSFER | 882 | 860 |
| FREE | 746 | 746 |
| 64 successive ALLOC and FREE pairs | 69,568 | 68,160 |
| MAP 4 KiB at offset 25 and UNMAP | 569 | 569 |

The 64-pair loop increased by 5.1–5.4% for B and 5.0–5.3% for E. Both check the live tag in the descriptor. Only issuance needs to locate a counter. Absolute timings and stale QUERY rejection costs appear in the linked reports.

## Why the failure matters

For both variants the guest keeps an old handle and recycles its owner number. It checks that the next 255 issuances in the same slot each reject that handle. On the 256th it deliberately uses the old handle to query, fill and read the replacement. Both permit this. A pass requires observing the limitation.

A second test holds slot 1 open while allocating and freeing slot 2 exactly 255 times. It replaces slot 1 once and initializes its byte to 33. A write of 77 through the original handle fails under B and succeeds under E. The current handle reads back 33 and 77 respectively. E can therefore fail even when the affected object has only been replaced once. Unrelated activity can advance its counter through an entire cycle.

The tests also exercise slot 255 after contraction and regrowth, invalid and round-trip transfers, RESIZE, stale operations including each COPY endpoint, a mismatched MAP tag, and cleanup. They check a cold restart with fresh objects. They do not establish cross-boot identity or exhaustive rollback under hardware failures. Neither variant retires identifiers. The bare run provides timing and space references and skips the generation-specific assertions.

## Reproduce

Follow the disposable emulator setup in [mmsspace](../mmsspace/README.md) with mmsobjects and its prerequisites present as siblings. Copy this directory to a fresh sibling for each mode. Inside each copy run bash test.sh with the single argument B, E or bare. Keep Python assertions enabled. Run python3 report.py again to validate saved logs, listings and traces. The scripts generate and modify disposable study files. Do not run them on production media.

Each mode runs two normal cycles per profile separated by COLD and a separate deliberate page-alias control per profile. Trace markers 210–218 bracket the short operations and loop, 230–231 bracket MAP and UNMAP. Markers 220–221 bracket stale QUERY, 222 follows the same-slot wrap and 223 or 224 follows the unrelated-traffic test. DMA uses 240–244 for those last markers. Compare timed intervals, since boot and console waits can vary.
