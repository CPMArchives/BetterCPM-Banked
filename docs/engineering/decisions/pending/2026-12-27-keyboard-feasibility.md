# Investigate system-wide keyboard macros and remapping

Subject: Console input and keyboard layouts
Category: Feasibility study
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026, BetterCP/M Banked. Owner approved the investigation only.

## Context

The roadmap lists optional keyboard services. The current leaf RSX format has no keyboard hook. A terminal may send characters without physical key positions.

## Decision

Investigate keyboard macros and remapping on cpmsim and RomWBW while preserving a 63 KiB TPA. Require evidence inside transient applications as well as at the prompt. Explore the owner's Dvorak layout and KBD /SHOW window ideas as demonstrations. Architecture, command syntax, default policy and release timing remain open.

## Alternatives

Host-only remapping is specific to each terminal. A CCP-only solution misses applications. Compare a common console filter with dispatch to an optional banked extension before selecting an implementation.

## Reason

An application and the command prompt should be able to use the same key assignments without losing program memory. The layout and viewer make input limitations and active mappings observable.

## Consequences

The investigation needs tests of status and read consistency, terminal sequences, recovery, batch input and memory usage. Distinguish TCAP drawing from preservation of screen contents. No production change or commitment to 1.4 follows from the study.

## Evidence

See docs/engineering/BANKED-1.x-ROADMAP.md, sdk/banked/README.md, docs/user/TCAP-BANKED.md and docs/engineering/BetterCPM-Banked-Keyboard-Macros-and-Remapping-Handoff.md. No prototype results have been claimed.
