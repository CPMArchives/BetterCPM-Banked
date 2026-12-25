# Adopt dynamic MMS object descriptors for ongoing development

Subject: BetterCP/M Banked MMS, cpmsim and RomWBW RC2014
Category: Resource allocation
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 25 December 2026. The owner approved the dynamic descriptor design. The implementer made it the default generator for subsequent isolated work.

## Context

The 2026-12-25-mms-storage-adoption layout supported 32 objects. Sequential shells and exchange services could consume those slots before exhausting available RAM. The 2026-12-25-mms-object-growth trial measured an alternative under EDR-0251.

## Decision

Adopt 32 through 255 seven-byte descriptor slots in a shared space for 544 records. Grow down against extents, prefer existing holes, enforce collision checks, undo failed growth and trim trailing holes without renumbering live slots. Retain the prior fixed study for comparison.

## Alternatives

Fixed enlargement reduces extent capacity even with few objects. Separate backing requires more storage and access machinery. A fixed 32-slot maximum would avoid these costs but limit clients.

## Reason

The experiment demonstrated expansion and contraction within the fixed budget and full TPA. No further owner rationale was recorded.

## Consequences

Slot 255 pins the extent ceiling at 289 until released. Trimmed slot history can be overwritten. The kernel relies on a trusted aligned limit. No production integration or physical qualification is implied.

## Evidence

See specifications/MMS-Q6-ACCESS.md and tools/studies/mmsobjects. The new default reproduced the c93e09583caa0dab5da55a642568b847bdd9282e study summary on both cpmsim variants and RC2014. Two cycles and all three alias controls passed. Fixed usage was 512 and 499 bytes respectively.
