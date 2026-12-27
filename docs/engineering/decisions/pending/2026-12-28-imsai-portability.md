# Use the IMSAI port to improve Banked portability

Subject: BetterCP/M Banked platform support
Category: Architecture
History: Accepted
Implementation: In progress
Assessment: Unassessed
Record: 2026-12-28, Banked development after 1.3, owner direction on the port objective only. Interface and test proposals remain open.

## Context

The existing cpmsim and RomWBW builds share substantial OS code. The cpmsim MMS loader reads port 20, checks for 16 banks and selects bank 15 through port 21. The IMSAI emulator has eight selectable 48 KiB banks, a fixed 16 KiB common region and a selector at 40h. Replacing the selector alone leaves incompatible discovery and allocation assumptions.

## Decision

The owner established improving portability to other banked machines as a primary goal of the IMSAI port. A working IMSAI boot is one milestone. The project must also identify which work a subsequent port can reuse. The owner has not selected a specific abstraction, binary format or minimum hardware model.

## Alternatives

An IMSAI-specific copy of the complete system could shorten initial integration but would duplicate policy and fixes. A universal runtime dispatch layer could accommodate more boards in one image but would need a measured case for its resident cost. The implementer proposes trying build-time bindings first, retaining local assembly where switching or firmware requires it.

## Reason

Memory topology, bank ownership, mapping and restoration, DMA behavior, boot and recovery can differ independently. A new disk controller need not imply a new memory manager. Firmware reservations can limit available RAM even on machines with the same physical capacity.

## Consequences

Proposed evaluation: describe cpmsim, RomWBW and IMSAI using the same platform questions. Identify shared policy and isolate hardware operations. Demonstrate the same application and MMS interfaces across the three builds, including nested mapping restoration, boundary transfers, warm recovery and accurate installed, managed and free memory reporting. Measure the 512-byte MMS resident limit, 63 KiB TPA target and 62 KiB fallback separately. Document remaining core edits and unsupported layouts. Do not assume every target has a readable selector or DMA into the currently mapped bank.

## Evidence

See docs/engineering/BANKED-CPMSIM-LINEAR.md, src/banked/mms/load.mac, src/banked/mms/rc, src/banked/mms/banks.inc and tools/banked_mms.py at e18bb190. The isolated IMSAI diagnostic at f19a27de confirms the memory and DMA behavior of the tested emulator only. A reusable interface and three-platform integration remain unproven.
