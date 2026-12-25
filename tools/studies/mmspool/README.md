# Q8.2 — Allocating small-object metadata from the general pool

Isolated BetterCP/M Banked 1.1 experiment, 25 December 2026. [Measured evidence](RESULTS.md). Uses the [bulk cleanup fixture](../mmsbulkfree/README.md) and the 255-slot G32 service. This is a separate experiment from [wide slots](../mmswide/README.md).

## What is dynamic

On demand a private owner (127) requests an ordinary allocation through the existing Z80 ALLOC. Each backing allocation contains one 128-byte descriptor record followed by sixteen equal-sized payloads. No group exists at startup. Its descriptor record holds sixteen eight-byte entries with owner, four-byte serial, first record, record count and an unused byte. Empty entries have owner zero. Only the descriptor record is initialized. Reuse is by size class. When its last child disappears the whole allocation returns to the ordinary pool. The record is read back on lookup. It cannot depend on an application keeping a private table in its TPA.

Backing allocations consume ordinary descriptors and one or more seven-byte extents. This breaks the recursion of asking the new object allocator to describe its own records. The same installation-wide G32 serial counter issues backing and child handles. Serial gaps are expected. The backing owner is unavailable to clients. A private group hint speeds consecutive access. A miss may scan every group. The study uses private calls 14–20 for allocation, free, read, write, query, transfer and owner release. These are Z80 services behind the original gateway. The client supplies a class of 128 or 256 bytes, zero offset, a record index in VALUE and a 128-byte buffer at B000h. The test QUERY returns the internal eight-byte entry for inspection. It is unsuitable as a public layout.

## Storage and limits

The fixed Bank 0 image remains 512 bytes for cpmsim EXX and 492 plus seven scratch for RC2014. Both retain the six-byte entry and borrowed overlay. The storage bank stays within the prior 0500h–1FFFh envelope. G32 planes at 0500h–07FFh serve backing objects. The bulk service reserves 0800h–12FFh, then 256 bytes each for owner summaries and occupancy counts. Plain uses 0800h–13FFh plus the occupancy array. Compared with the Q7.7 build this spends 1280 bytes of the shared table. Extents and descriptors now divide 1500h–1EDFh, or 361 complete seven-byte records. The original 32-byte gap, COPY scratch and switcher shadow remain. COPY scratch doubles as the metadata buffer under serialized access.

With one extent per group and no ordinary objects, floor(361 / 2) = 180 backing allocations. Sixteen children per group gives 2880. Ordinary allocations, fragmentation and multiple size classes can lower this limit. Ordinary standalone object capacity is also reduced to at most 180. These costs would need resolution before adopting this layout.

| Live 128-byte children in full groups | Groups | Payload KiB | Metadata KiB from pool | Total KiB charged |
|---:|---:|---:|---:|---:|
| 1024 | 64 | 128 | 8 | 136 |
| 2048 | 128 | 256 | 16 | 272 |
| 2880 | 180 | 360 | 22.5 | 382.5 |

Each full group costs eight metadata bytes per child, or 6.25% of 128-byte payload. The first child alone costs 2176 bytes including space for fifteen more. A single 256-byte child starts a separate 4224-byte group. INFO measures remaining physical units outside backing allocations. It cannot report available holes within them in this prototype.

## Release alternatives

Plain reads each descriptor page and calls DROP on empty groups. Bulk marks homogeneous groups using a one-byte owner summary updated on insertion or transfer. Zero means possibly mixed. For a matching homogeneous group there is no need to fetch the descriptor page. Mixed pages are scanned and rewritten when necessary. A temporary 80h parent tag marks complete groups for the Q7.7 bulk sweep using masked owner zero. No user can request this identity. The sweep assumes intact tables, serialization and uninterrupted execution. An interruption after marking or a failed page write needs recovery engineering. A mixed group remains conservatively mixed even when only one owner remains.

## Tests and reproduction

Use a disposable tools/studies directory with the parent mmsbulkfree dependencies and expanded instrumented emulators from mmsfast. Keep Python assertions enabled. Supply LAB, REPO, KIT, assembler PATH and PYTHONPATH as in the parent. Never use real disks.

~~~bash
for v in cp rc; do
  for variant in plain bulk; do
    bash mmspool/test.sh "$v" "final$variant" "$variant"
  done
done
~~~

The installer verifies an empty pool. BIG.COM runs before allocation and again between two separate COM clients. The first client creates 2048 objects, checks all serials and writes a record per object. The second reconstructs the expected serials, queries and reads every object and checks the first two and last bytes of each. It adds a 256-byte object, writes both records, rejects a third and checks distinct data. Tests cover hole reuse, stale handles, transfer, wrong owner, retention of the last group for a survivor, 16 free units versus 17 required, exact fit, repeated refusal and recovery of an entire 8 MiB allocation. The large allocation is a capacity check. The test does not read all 8 MiB.

The final workload assigns the first of each sixteen to owner 2 and the other fifteen to owner 1. It verifies INFO at 1024 and 2880, rejects 2881, checks the last survivor and measures both release passes. Removing 2700 children leaves 180 survivors and all 382.5 KiB charged. The last pass releases everything. The harness repeats after COLD. The RC runner verifies the unmodified ROM hash. The disk workload from the parent is omitted to isolate allocation behavior.

## Boundaries

This demonstrates dynamic metadata for small objects alongside ordinary allocations. It does not extend every existing MMS operation to grouped objects. In particular MAP, COPY, FILL, RESIZE, reservations and automatic abandoned-mapping cleanup for children remain open. PALL is explicit and distinct from parent FREEALL. It must be integrated with termination before release. No guarantee is made for firmware ownership, interrupts, media or metadata corruption, arbitrary caller buffers, random access latency or real hardware. The 8 MiB paging ports are emulator extensions. XSUB remains displaced. The 63 KiB test covers the normal unmapped application space.
