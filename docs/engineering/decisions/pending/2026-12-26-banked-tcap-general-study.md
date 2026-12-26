# Broaden the Banked popup investigation to general TCAP development

Subject: BetterCP/M Banked 1.x terminal architecture
Category: Scope and verification
History: Accepted
Implementation: In progress
Assessment: Unassessed
Record: 26 December 2026. Owner accepted the broader study and commissioned Q1. The audit method is an implementer choice. Acceptance covers scope only.

## Context

Popup windows depend on display behavior that varies between release disks, integrated engineering builds and isolated fixtures. The earlier window-service-boundary proposal raised the question of grouping optional services within TCAP. An architectural choice requires a profile-specific baseline.

## Decision

Use one general TCAP development investigation for terminal capabilities, personalities, rendering, input translation, screen and window operations, application access, configuration and lifecycle. Retain the cooperative popup and menu demo as a client. Begin with the shipped application path on both emulator families at 62 and 63 KiB. Record guest behavior separately from source contracts and experimental builds. Preserve EDR-0108, EDR-0148 and EDR-0269. Keep console reception with character services and virtual consoles conditional under EDR-0101.

## Alternatives

A popup-only study could silently substitute direct ANSI output for portable discovery. Treating the older integrated providers as shipped Banked services would skip the actual registry and routing constraints. Waiting for every terminal type before testing a client would delay the basic proof.

## Reason

A portable client needs to know whether a capability is active on its route. Successful output on an ANSI endpoint alone cannot answer that question.

## Consequences

Measure the common, private, transient and optional costs separately before selecting a provider or committing an ABI. Retain the 63 KiB target, 62 KiB fallback, ordinary console and raw recovery. No new release gate, public calls, mandatory memory, provider placement, production code or hardware qualification is approved here.

## Evidence

See docs/engineering/BANKED-TCAP-Q1.md and tools/studies/tcap at this revision. Baseline is banked-v1.1, compared with df07b9a3. The guest audit and separate cpmsim fixture establish different levels of evidence. The earlier scope is recorded in PR #41 and the window-service-boundary proposal in PR #42.
