# Recover abandoned shell transfers at the native CCP lifecycle checks

Subject: Banked 1.3 candidate and hybrid ECP
Category: Experimental integration and resource limits
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Implementer follow-up to the owner-directed interrupted handoff study under EDR-0861.

## Context

The explicit-close study used an experimental reservation and put identity checks at 11B5h. The native shell reader occupies 11B8h through 11FFh. A normal shell transfer also terminates via warm boot.

## Decision

Use the native loader and input phases to recognize abandonment, with the accounting comparison in the shell overlay. Preserve the three-level candidate contract. Also exercise four levels with a private reduced-state SDK in a separate build. Retain the original four-level PR #65 evidence separately.

## Alternatives

An unconditional warm reset loses valid commands. Relying solely on an explicit close leaves unfinished transfers to the operator. The prior four-level service fits a different frame format without the native drive and user identity. Adding a second allocation would change the resource comparison.

## Reason

The CCP knows when a published line or an eligible return exists. A service in an unfinished phase after its client exits needs cancellation before an unrelated client can take over.

## Consequences

The fourth-level comparison changes application capacity and needs matched clients. It cannot justify enabling a fourth level for existing SDK programs. The source profile remains experimental.

## Evidence

See docs/engineering/evidence/2026-12-26-ecp-auto and the earlier session evidence from PR #65. Physical hardware and production release are outside this study.
