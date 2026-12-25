# Q8.2 — Separate descriptor, extent and payload allocation

25 December 2026. Isolated Z80 feasibility experiment for BetterCP/M Banked 1.1 on expanded cpmsim EXX and RC2014 RomWBW. [Measurements and trace excerpts](RESULTS.md). No production installation. Compare [grouped small objects](../mmspool/README.md) and [bulk release](../mmsbulkfree/README.md).

## What was tested

The existing fixed kernel obtains a single 8 MiB backing allocation at installation. The replacement experimental service manages its 65,536 logical records by ordinal using the existing bank transfer routines. It never asks the parent to describe each new page. Records 0–63 hold an 8192-byte bitmap. The remaining 65,472 records serve any mixture of descriptor pages, extent pages and user data. A cached bitmap record is authoritative until replacement. This setup dedicates the parent pool to the experiment and charges the bitmap even when empty. Production coexistence with other direct parent clients is unproven.

Each 128-byte descriptor page holds twelve 10-byte entries (owner, G32 serial, three-byte exact logical size, two-byte extent head). Each extent page holds sixteen eight-byte entries (live flag, first unit, length, next reference and one unused byte). A reference contains a page ID and an offset in the page. Both tables grow and shrink independently. A nonempty page remains allocated even with one entry. Each directory has 255 usable page IDs, allowing 3060 descriptors and 4080 extents. The widths differ from the earlier seven-byte layout and separate serial arrays. They are experimental choices.

On allocation the service rounds the requested size up to 128-byte units, gets individual free units and combines consecutive ones into runs. It prepends each completed run to the object's extent chain. Logical access walks from the tail using the rounded object length. Shortage during construction undoes the current run, earlier linked runs and descriptor. G32 advances on successful issuance and transfer. A release clears logical ownership and returns payload units immediately. When the final entry goes away its page returns to the same pool. No payload relocation is required. Data is left uninitialized on allocation. Newly assigned metadata pages are initialized.

## Memory accounting

The fixed slot still uses 512 bytes on cpmsim and 492 plus seven scratch bytes on RC2014. The common gateway uses the existing six-byte entry and an overlay in borrowed switcher space. BIG.COM verifies 0100h–FCFFh while unmapped. The banked code and structures below are additional to the fixed slot.

| Storage bank | Study use |
|---|---|
| 0800h–13FFh | Private services, local state, transfer template, cpmsim alignment padding and helper |
| 1400h–19FFh | Two directories of three 256-byte arrays each (occupancy and physical address) |
| 1A00h, 1B00h, 1C00h, 1D00h | Four 128-byte buffers for descriptors, extents, bitmap and payload |
| 1E00h | One seven-byte parent extent |
| 1F80h–1FFFh | Saved switcher workspace |

Capacity in KiB includes the bitmap. At least one descriptor and one extent page are needed for a live object. The largest single tested payload is 65,470 records or 8,380,160 bytes. A one-record larger request has room for data and a descriptor page but no extent page. It failed, recovered all 65,472 free records and the subsequent exact fit succeeded. Freeing that object restores 8184 KiB while the bitmap stays installed.

| Guest checkpoint | Payload records | Descriptor pages | Extent pages | Pool KiB charged |
|---|---:|---:|---:|---:|
| Empty | 0 | 0 | 0 | 8 |
| 1024 variable objects | 4608 | 86 | 64 | 602.75 |
| 2880 variable objects | 12960 | 240 | 180 | 1680.5 |
| 3060 including 180 added objects | 13140 | 255 | 192 | 1706.375 |
| 2880 one-record objects | 2880 | 240 | 180 | 420.5 |
| 180 survivors, every sixteenth | 180 | 180 | 180 | 75.5 |

In the matched one-record workload the earlier grouping charged 382.5 KiB both before and after freeing 2700. This implementation starts 38 KiB higher but returns 345 KiB (337.5 KiB payload and 7.5 KiB descriptors). It retains sparse metadata pages. The end state costs 307 KiB less than grouping. The earlier installation had no fixed bitmap.

## Verification

The first COM creates objects cycling through 1, 129, 383, 512, 513, 767, 896 and 999 bytes. It checks serials and writes a pattern to each final logical byte. A maximum-size program then exercises the TPA. A different COM reconstructs all 2880 handles, checks their lengths and reads the patterns. Another 180 allocations fill the descriptor directory. Allocation 3061 fails and the last object remains queryable. After owner cleanup every one of the 180 original survivor patterns is rechecked.

For the fragmentation case 32 alternating holes are made among 64 objects. The new 4097-byte allocation uses 33 extents. Six descriptor pages remain allocated while the extent table grows from four to five pages. The guest writes one byte per run, rejects read and write past the end, transfers ownership, rejects the old handle and wrong owner, verifies the pattern in each run, frees the object and checks the extent table returns to four pages. Then follow the large refusal and exact fit and a separate replay of the grouped study's 2880 equal-size objects.

Plain writes every changed nonempty metadata page during release. Bulk defers writes during explicit FREEALL until page eviction or return, discarding pages that become empty. Flags remain in the storage bank. The mechanism still visits each released object and unit. The experiment assumes no interruption or backing I/O failure. No recovery guarantee is established for dirty caches.

## Reproduction and exclusions

Use a disposable tools/studies copy and the instrumented expanded setup for mmsbulkfree with LAB, REPO, KIT, assembler PATH and PYTHONPATH set. Keep Python assertions enabled. The parent runner verifies the original RC ROM hash and writes temporary media only.

~~~bash
for v in cp rc; do
  for variant in plain bulk; do
    bash mmsind/test.sh "$v" "$variant" "$variant"
  done
done
~~~

Each run covers two cycles separated by COLD. Markers 230–232 time allocations with writes, 233–234 query and read, 235–236 mixed-size release, 237 survivor verification and cleanup, 238 fragmentation, 239 failed large allocation, 240 exact fit and cleanup, 241–242 equal-size release and 243 final cleanup. The interval ending at 241 includes allocation. The check script verifies terminal results, markers, repeated timing and selected assembly boundaries.

Supported test operations are ALLOC, FREE, QUERY, INFO, TRANSFER, explicit FREEALL and single-byte READ/WRITE at a 24-bit offset. BOOT is a private installer operation. This study replaces the banked service layer. It does not qualify the full interface, arbitrary-length transfers, MAP/UNMAP, RESERVE, COPY, FILL, RESIZE, automatic exit integration, random lookup cost, interruption, XSUB relocation, physical hardware or stock paging capacity. The guest checks selected bytes and counts. It does not compare all payload bytes. Expanded emulator ports, trusted owner and disabled interrupts remain study assumptions.
