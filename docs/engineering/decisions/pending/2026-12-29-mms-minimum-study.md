# Measure MMS compatibility and allocator requirements separately

Subject: BetterCP/M Banked memory management
Category: Compatibility and minimum hardware
History: Proposed
Implementation: Not established
Assessment: Unassessed
Record: 29 December 2026, Banked, owner-authorized investigation of zero-pool behavior and minimum physical RAM

## Context

A proposed 128 KiB Model 4 layout commits every bank. Other machines can have more physical RAM but no allocatable pool. Applications using the same Banked interface need predictable behavior when extra memory is unavailable.

## Decision

The owner approved a combined investigation. Compare the existing unavailable path with a minimal compatibility stub and measure the smallest usable full allocator separately. Retain the 512-byte resident limit, 63K TPA and 62K fallback. Treat 128 KiB as the reference core and 256 KiB as a practical hypothesis. No universal hardware floor or change to discovery semantics has been adopted.

## Alternatives

Requiring the entire allocator on every machine could waste resident space. Omitting the interface may leave old clients unable to explain a refusal. Fixing a 256 KiB minimum now could unnecessarily exclude intermediate systems. Keep the existing behavior as the experimental control.

## Reason

A useful status response, successful allocation and support for a 64 KiB object have different resource requirements. Current bank selections and firmware ownership also influence deployment.

## Consequences

The study must account for resident and displaced costs and distinguish no pool, exhaustion and recovery failure. A new public capability signal or a requirement to reclaim storage would need separate approval. Production stays unchanged.

## Evidence

See docs/engineering/BetterCPM-Banked-MMS-Minimum-Handoff.md, specifications/MMS-Q10-INTERFACE.md and docs/engineering/MMS-DEPLOYMENT.md. The existing cpmsim and RomWBW results establish deployment behavior only. The proposed stub and lower thresholds remain untested.
