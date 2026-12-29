# Investigate a stateless zero-pool MMS profile separately from full allocator minima

Subject: Banked MMS, platform RAM geometry
Category: Compatibility, memory and engineering feasibility
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-29, Banked 1.3.1, owner-authorized investigation only, EDR-0861

## Context

The proposed 128 KiB Model 4 core may leave no bank for MMS. Existing cpmsim and RomWBW installers have distinct deployment and ownership constraints. A 64 KiB gross pool does not imply a 64 KiB logical object.

## Decision

For the experiment, preserve public MMS 1.0 and the 512-byte fixed slot, 63K TPA and absent 62K fallback. Compare existing absence with an explicitly selected stateless implementation of all capacity-zero forms, not a discovery-only advertisement. Reduce the cpmsim bank-count boundary and cap the claimed RC pool without transferring excluded storage ownership. These are implementer study choices, not owner acceptance of a new product policy. Keep failed recovery distinct from intentional zero capacity.

## Alternatives

Retain only absence (safe but gives no successful INFO); discovery alone (would advertise unsupported 1.0 services); full machinery with no pool (unnecessary dependencies); unconditional 256 KiB minimum (unsupported across geometries). Defer automatic detection and ABI changes.

## Reason

A 346-byte cpmsim prototype is practical without allocating an extra bank. Native tests establish that full services can operate on 32 KiB managed and a 64 KiB object requires at least the tested 96 KiB increment. A capped RC pool does not measure minimum physical RAM. Existing 128 KiB and 256 KiB Model 4 budgets are still conditional.

## Consequences

Further RC landing-page adaptation, compatibility edge conditions, contiguous MAP and platform tests are required. Do not adopt a default policy, set a hardware minimum, alter storage ownership or change public ABI absent owner approval. No release or merge.

## Evidence

[Feasibility report](../../BetterCPM-Banked-MMS-Minimum-Feasibility.md), [study](../../../../tools/studies/mmsminimum), and native transcripts. Qualification by implementer only; no independent assurance.
