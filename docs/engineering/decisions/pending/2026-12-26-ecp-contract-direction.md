# Adopt the single-pass ECP contract and investigate shared command context

Subject: Banked extended command processing
Category: Interface and lifecycle
History: Accepted
Implementation: Partial
Assessment: Unassessed
Record: 26 December 2026, Banked. Project owner accepted the five design directions and authorized investigation of shared execution context. Exact interface and limits remain open.

## Context

A resolver must preserve a 127-byte effective line, recognize cancelled work and avoid unbounded expansion across commands and scripts. EDR-0080 governs submitted history. EDR-0098 and EDR-0293 preserve single-pass behaviour.

## Decision

Use the ordinary command tail with an optional versioned context query. Distinguish decline, handled, replace, cancel and error. Keep a reply provisional until normal completion and let cancellation override it. Dispatch replacements without a second alias or variable expansion. Permit one fallback per logical command, with inherited depth and a shared automatic execution budget.

## Alternatives

A tail alone lacks origin. A header in the same transfer reduces text capacity. MMS objects impose an unnecessary dependency. Binding on publication defeats cancellation. Treating every warm boot as cancellation loses valid returns. A global disable prevents legitimate sibling commands. Remembering all visited text costs space and misses renamed cycles. A per-dispatch flag alone loses ancestry at script boundaries.

## Reason

The earlier guest comparison demonstrated a queued replacement surviving cancellation and a script reaching a fresh resolver. The accepted combination preserves ordinary returns and limits automatic work across sources.

## Consequences

This establishes behaviour only. Determine ownership, source transitions, error policy, public service discovery and limits through separate work. No permanent selector, release assignment or permission to merge production changes follows.

## Evidence

[Four-profile comparison](../../evidence/2026-12-26-ecp-interface/README.md) at 4f08a333. The cancellation latch and single expansion were exercised. Five public response codes and a general execution context were not implemented in that comparison.
