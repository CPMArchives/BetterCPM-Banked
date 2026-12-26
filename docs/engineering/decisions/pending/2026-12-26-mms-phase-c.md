# Qualify the combined MMS image with independent guest expectations

Subject: BetterCP/M Banked 1.1 Phase C, cpmsim and RomWBW
Category: Qualification
History: Recorded
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner authorized autonomous isolated qualification. Campaign design is the implementer's choice.

## Context

Individual prototypes use different addresses, packet conventions and simulated identities. A previous test even rewrites the old switcher vector.

## Decision

Pin the starting point to the Phase B combined image at 662374fe517f57ab47b09fb50b8c15927cf24aff. Rebuild on both emulators. Use the approved interface as the oracle and retain real BIOS calls. Distinguish forced conditions, observed failures, retests and outstanding gates.

## Alternatives

Unmodified legacy fixtures can overwrite the new code or assume raw owner authority. Repeating only the smoke test would miss interaction failures.

## Reason

A guest that makes its own predictions can challenge the implementation without sharing its decoder.

## Consequences

The paired laboratory cannot certify physical hardware, production ownership wiring or independent assessment.

## Evidence

See tools/studies/mmsphasec and the Phase B report.
