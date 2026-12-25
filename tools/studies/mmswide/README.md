# Q8.2 — 320 simultaneous MMS objects

Isolated experiment for BetterCP/M Banked 1.1, 25 December 2026. No changes to production code, shipped disks or ROM. [Guest evidence](RESULTS.md) and [parent cleanup study](../mmsbulkfree/README.md).

## Design

Widening only the slot number leaves 544 shared records. Each live object consumes a descriptor and at least one extent, so even ideal packing caps that layout at 272. This trial also moves the service and extent base within cpmsim bank 3 or RC2014 page 60. Three arrays of 320 serial bytes, seven-byte descriptors, seven-byte extents and full G32 validation coexist. WIDTH and private slot indices are words. Slots start at zero. Reserve capacity for at least 32 descriptors, reuse holes and trim tails. The private INFO high vacancy byte goes to AA1Eh. There is no new public ABI.

| Storage range | Experimental use |
|---|---|
| 0040h–03FFh | Three arrays, 960 bytes |
| 0400h–0CFFh | Service reservation, 2304 bytes. Linked images 2304 cpmsim including alignment and 2110 RC. STAGE starts at 07E8h |
| 0D00h–1EDFh | 4576 bytes, 653 whole shared records plus five bytes. At width 320 there are 333 extent positions, 13 above the single-extent minimum |
| 1EE0h–1FFFh | Existing gap, COPY scratch and switcher shadow unchanged |

This expands the reserved range down from 0500h by 1216 bytes. The code reservation increases by 256 bytes, the serial reservation by 192 and the shared area by 768. Bank 0 remains 512 bytes on cpmsim EXX and 492 plus seven scratch on RC2014. The common six-byte entry and temporary switcher overlay are separate as before.

Extent tags hold the low slot byte. During serialized FREEALL the lower candidate must be live and its two-byte key must match the first physical unit of the object. Otherwise an intact table implies the candidate 256 slots higher. Live allocations have distinct first units. This keeps a single stable pass. The rule relies on valid metadata and no concurrent temporary resize. It cannot distinguish a third candidate or safely repair corrupted records. The lookup of a public serial uses all four bytes and owner. No old live table can be reinterpreted.

## Results

Two cycles per workload with COLD in between. Milliseconds are T-states at 7.372 MHz including client and marker overhead. Exit intervals end just before BIOS reentry.

| Workload | cpmsim ms | RC2014 ms |
|---|---:|---:|
| Previous Q7.7 exit, 253 released of 255 | 13.627 | 13.612 |
| Wider code, same 253 of 255 | 19.857 | 19.842 |
| Wider code, 318 released of 320 | 24.835 | 24.820 |
| 320 successive allocations and serial checks | 6569.729 | 6542.773 |
| Two refusals, INFO and 320 successful queries | 609.900 | 604.985 |

The full allocation batch repeatedly scans growing tables. Its timing is cumulative. The 320-object limit still binds with 65,216 free 128-byte units (8152 KiB) when each object holds one unit. Extra fragmentation can cause earlier refusal. No production workload distribution is assumed.

## Checks and limits

Markers 240 and 239 start the small and large controlled exits. Marker 241 ends each. The large wide run maps object 319, including normal UNMAP, before the abandoned mapping test. Markers 244 and 245 confirm survivor and stale-handle checks. Marker 246 follows fragmented transfer, resize, release and full allocation tests. Pairs 247–248 retain the parent 255-slot release workload. Marker 249 follows recovery. The wide run adds 250–251 for unique serials 590–909, then failed ALLOC and RESERVE, INFO and QUERY for every live object through 252. Through 253 test slots 0, 255, 256 and 319, cross-slot COPY, WRITE, successful and refused RESIZE, FREE, stale serial, slot reuse for a reservation, ownership transfer, surviving data and full 8 MiB allocation after cleanup. This checks selected bytes and capacity. It does not scan all payloads. An initial fixture failed COPY after the abort poisoned the unused destination offset. Initializing all three TOFF bytes fixed the client.

Both profiles ran BIG.COM through FCFFh twice and exercised mounting, copying, deleting and configuring storage. DI, trusted owner, expanded emulator memory and displaced XSUB remain assumptions. The original ROM hash is checked. The parent watch counters cover only 0500h–07FFh. They cannot establish exclusive post-boot use of the newly occupied low region. Validate storage ownership, reset, interrupt behavior and real hardware separately. No optional DMA qualification.

## Reproduce

Use disposable tools/studies copies and the instrumented expanded fixtures from [mmsfast](../mmsfast/README.md) and [mmsexit](../mmsexit/README.md). Set LAB, REPO, KIT, assembler PATH and PYTHONPATH as in the parent. Keep Python assertions enabled.

~~~bash
for v in cp rc; do
  bash mmswide/test.sh "$v" control
  bash mmswide/test.sh "$v" wide
done
~~~

Both variants use the same widened service. Control uses the original 255-object workload. For the original code comparison use mmsbulkfree bulk. The checker can also run separately from a generated platform directory using check.py with the platform and variant.
