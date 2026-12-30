# Retain the split command host and disclose interrupt latency

Subject: Banked 1.5 CCP composition
Category: Performance
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 30 December 2026, implementer choice for developer qualification

## Context

The earlier [expansion experiment](2026-12-30-ccp-expansion-cost.md) showed that terminal timing masked the guest cost. Moving more services that depend on Bank 0 data would increase transfers. A passing interrupt-driven device test cannot bound time spent with interrupts masked.

## Decision

Retain the split, full-window path for the developer matrix. Pair instruction counts with the longest gap between maskable interrupt opportunities inside the same dispatch window on both emulator families. Report command workload, observation boundaries, stack depth and excluded cases. Track unpaced input separately against the released control.

## Alternatives

Measuring only elapsed host time hides mapping work. Enabling the shorter copy without exercising all error paths changes the comparison. Adding interrupt enable points inside a temporary mapping requires reentry and recovery work that the measurement alone cannot justify.

## Reason

The shared command state and callbacks depend on a consistent bank and stack. Distinguish evidence about interleaving from evidence about peripheral latency.

## Consequences

Retaining full transfers increases the measured RomWBW VAR dispatch gap from 43,553 to 462,000 T-states. No maximum latency guarantee follows. Driver checks and instruction observations have different coverage. This choice does not approve performance for publication or introduce a timing threshold.

## Evidence

[Integration report](../../2026-12-30-ccp-integration.md), [paired observers](../../evidence/2026-12-30-ccp-observers.json), [RomWBW counter](../../../../tools/ccp15/romcounter.inc) and [cpmsim observer](../../../../tools/ccp15/gates.h).
