# Dynamic object descriptors on the 63 KiB builds

[Guest results](RESULTS.md) · [Earlier fixed table](../mmsspace/README.md) · [Growth and trim](growth.mac) · [Collision workload](stress.mac)

Isolated BetterCP/M Banked 1.1 feasibility study, 25 December 2026. The owner approved dynamic descriptors as the new isolated development baseline. Run `bash setup.sh cp`, `bash setup.sh dma` or `bash setup.sh rc` in a fresh study copy to generate an individual build. No ROM, production image, shell or exchange service was changed.

## What grows

Each **object** needs a service descriptor. Each physically contiguous piece of an object needs an **extent**. Both records are seven bytes. The 3,808 bytes at 1000h–1EDFh can therefore hold 544 records in total. Extents grow from 1000h up. Slot i starts at 1EE0h minus 7i. Slots grow downwards without touching the 32-byte gap, COPY buffer or switcher shadow. No data-pool units are reserved for expansion.

| Descriptor width | Descriptor bytes | Extent ceiling | Extra extents beyond one per object if full |
|---:|---:|---:|---:|
| 32 | 224 | 512 | 480 |
| 64 | 448 | 480 | 416 |
| 128 | 896 | 416 | 288 |
| 192 | 1,344 | 352 | 160 |
| 255 | 1,785 | 289 | 34 |

Width is the greater of 32 and the highest occupied slot. ALLOC and RESERVE search for holes first. A full table tentatively extends by one slot unless the one-byte index would wrap. The allocator checks the proposed boundary before each extent insertion. Only successful acquisition writes the descriptor. Failure restores the width. FREE and FREEALL trim trailing holes without renumbering surviving slots. A single surviving slot 255 can therefore hold the ceiling at 289 even if 254 slots are vacant. INFO reports holes within the current width. Zero holes does not rule out growth and positive vacancies do not guarantee allocation.

The fixed code grew by three bytes and the storage service area by 90 bytes on each build. The private allocator takes the proposed ceiling in HL and patches its comparison operand. The trusted library always allocates under kernel owner 127 and checks logical ownership in its own layer. This replaces the kernel's variable ALLOC owner validation. It assumes writable code, aligned trusted boundaries, serialized entry and disabled interrupts. Never expose this internal call to clients. The other kernel operations retain their owner checks. The service library keeps STAGE at 0BA5h and dispatch at 0C25h. The 63 KiB TPA check covers 0100h–FCFFh outside a live map. XSUB remains displaced. Expanded emulators do not qualify a physical board.

## Reproduction and evidence

Use the disposable siblings, binaries and environment from mmsspace. Keep mmsspace and mmsmap beside a fresh copy of this directory. Run bash test.sh there with assertions enabled and capture stdout. The harness generates Z80 sources from the approved move layout. Run python3 report.py to recheck traces and logs. In another clean copy run bash negative.sh to disable the ceiling branch on EXX and RC2014. Use disposable media only.

The positive workload runs twice around COLD on each profile. It includes the previous service suite, all 255 one-byte slots and rejection of a 256th request. One active 4 KiB object and 254 reservations of 4 KiB each remain live across BIG, CONFIG, mount, file copy, erase and unmount. The guest queries all sizes, verifies the first object's contents, releases everything and checks the 32-slot minimum and free pool. The later full-pool page and MAP tests exercise reuse and alias detection. The suite timings include much more work than the fixed-table study and cannot measure per-call overhead by subtraction.

The collision test fills the pool, including one large allocation in slot 2. It frees 36 alternating one-unit objects and forces a single 36-extent allocation. A preliminary test left a large free tail and correctly found a single contiguous extent instead. After releasing slot 2 and refilling 35 holes, 254 objects use 289 extents with slot 255 live. One slot and 65,247 units remain free. A new allocation must fail at check D. Freeing slot 255 permits 290 extents. Filling slot 71 and resizing slot 254 exercises the temporary 290th record. Growing to 255 must then fail without changing free space or making slot 255 queryable. Releasing the fragmented object enables regrowth. Slot 255 rejects invalid transfer, changes owners, survives the first owner's cleanup and supports a byte write and read. Releasing the remaining owner returns the table to 32 and restores all 65,536 units.

Both deliberate guard removals triggered MMS FAILD before the alias probe. The normal alias controls detected the injected page fault later. No test establishes general rollback after a device fault, stale-handle rejection, the public INFO contract or automatic OS cleanup. Linear scans may matter under heavy churn. Retaining all 512 extents at maximum width would require another 1,561 bytes at this record size. Separate backing storage remains an alternative if fragmented workloads justify it.
