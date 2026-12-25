# Compare MMS table formats before choosing the minimum allocation unit

Subject: BetterCP/M Banked memory management on cpmsim and RomWBW
Category: Resource allocation and feasibility studies
History: Accepted
Implementation: In progress
Assessment: Unassessed
Record: 25 December 2026, Banked 1.1 study. Owner direction covers the comparison order only.

## Context

The linked-page experiment in EDR-0319 uses an eight-bit page index with FFh reserved. At 512 bytes per page the resulting limit is 127.5 KiB. EDR-0317 and EDR-0318 describe its private interface and external metadata. The 512-byte Bank 0 slot and the external table are separate budgets.

## Decision

Examine alternative allocation table designs before committing to a minimum allocation unit. The owner authorized this study. No production format, allocation size, transfer size or test threshold was selected. The illustrative models below are engineering proposals.

## Alternatives

Selecting 512 bytes from the prototype alone or 128 bytes from the CP/M record size alone would settle the unit first. Both sizes remain candidates alongside 256 bytes. Compare wider chains, bitmaps with object and run descriptors, free lists, indexed page maps and mixed designs.

## Reason

The application mix is unknown. Software can hold a single buffer or many independent objects for the same data. Metadata may scale with managed capacity, live objects, or fragmentation. The table design therefore changes the cost of a smaller unit.

## Consequences

A fair comparison includes rounding, reserved metadata, failure when descriptors run out, traversal and bank switching, and fixed code size. Compare compact and fragmented layouts. A smaller bitmap alone cannot establish that an allocator fits.

## Evidence

EDR-0319 documents the experimental baseline. For 256 KiB of managed payload, 128-byte units give 2,048 entries. Three bytes per entry cost 6,144 bytes, while one occupancy bit per unit costs 256 bytes before descriptors. At 512 bytes the corresponding costs are 1,536 and 64 bytes. These are calculations only. Production code size, timings and workload distributions remain unverified.
