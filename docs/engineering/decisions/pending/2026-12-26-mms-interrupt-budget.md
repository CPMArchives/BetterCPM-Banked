# Adopt the revised MMS stacks and a provisional interrupt budget

Subject: BetterCP/M Banked MMS gateway on expanded cpmsim and RC2014 RomWBW
Category: Stack capacity and platform qualification
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner concurred with the revised experimental baseline and requested production interrupt-path qualification. The working budget remains provisional.

## Context

The 16-byte validation area suffered a two-byte overwrite with a 16-byte test interrupt frame during a live switcher save.

## Decision

Carry forward 22 banked validation bytes and 48 common service bytes. Budget up to 16 total bytes on the interrupted stack including the CPU return word for a non-nested maskable interrupt. Verify actual platform routing before relying on this allowance.

## Alternatives

Keeping the smaller area failed the adverse test. Spending another allocation unit was avoidable by shortening two range checks. The 20-byte test frame left no validation margin.

## Reason

The revised implementation passed the synthetic 16-byte trials on both targets with observed interrupt-point margins of four and eight bytes.

## Consequences

This preserves the fixed slot and TPA. It grants no permission to enable interrupts under an incompatible bank mapping. Additional private handler stacks need separate accounting.

## Evidence

See 2026-12-26-mms-adverse-irq and tools/studies/mmsirqstack at 53b15e14dbba09f71484417f561d0362f407bf00.
