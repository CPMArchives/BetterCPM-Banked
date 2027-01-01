# Consolidate live command table validation and bound cross-bank edits

Subject: Banked 1.6 command environment ownership
Category: Architecture
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 31 December 2026. Owner authorized Phase B consolidation. Validator ownership, copy boundaries and measurement design are developer choices.
Related: EDR-1167, EDR-1170, EDR-1171

## Context

The Phase A study in PR #141 identified repeated movement of the command environment. The host and Bank 2 had overlapping validation responsibilities.

## Decision

Experiment with Bank 0 as the sole authority for live table validation. Refresh the used prefix at each consumer and limit ordinary edits to the union of old and new prefixes. Keep full stack restore and separate non-destructive import checks.

## Alternatives

Retain mirrored full-table validation, share a cached snapshot across dispatch stages, or skip expansion for apparent literals.

## Reason

The second validation detected intervening edits and corruption in emulator tests. Callbacks and alternate entry paths undermine snapshot reuse. Literal commands can resolve to aliases. Bounded movement removes most short-command transfer overhead while preserving these semantics.

## Consequences

The split CCP gains internal headroom. Ordinary sampled stack peaks rise by two bytes. Dense reads benefit less. Combined integration, interrupted write recovery and independent assessment remain open. No production change or release authorization.

## Evidence

[Phase B report, reproduction and paired evidence](../../2026-12-31-banked16-owner.md).
