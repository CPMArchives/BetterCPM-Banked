# Count registered CTC callbacks separately from CPU entry

Subject: Banked 1.5 timer evidence
Category: Performance
History: Experimental
Implementation: Implemented
Assessment: Unassessed
Record: 31 December 2026, Dynamic CCP test method following independent review of PR 130

## Context

Engineering Assurance found that the synthetic IM1 trial produced unclaimed interrupts and diagnostic traffic. The owner authorized the 1.5 correction and independent review. The transfer implementation remains unchanged.

## Decision

For the requested focused review, retain synthetic records as CPU entry only. Pair a registered CTC workload with the shipping bounded CTCH service on released 1.4.1 and corrected 1.5. As an implementer measurement convention, compare verified return with the next actual device expiry. Separate coalescing, unpaired acknowledgments and cancellation from completion.

## Alternatives

Counting CPU entries includes unclaimed requests. Counting only successful bounded calls hides coalescing. Changing emulator polling would change the paired reference conditions.

## Reason

The existing emulator can delay presentation to the CPU. Observing that stage separately avoids assigning the whole delay to command processing.

## Consequences

The paired boots demonstrate callbacks and recovery but miss deadlines. Sustained service remains unqualified. This experiment adds no production interface, release threshold or hardware claim. Independent assessment and Coordinator authorization remain outstanding.

## Evidence

[Paired traces and handoff](../../2026-12-31-ccp15-ctc.md), [independent finding](https://github.com/CPMArchives/BetterCPM-Banked/pull/130#issuecomment-8242659343) and [transfer decision](2026-12-30-ccp15-transfer-checkpoints.md).
