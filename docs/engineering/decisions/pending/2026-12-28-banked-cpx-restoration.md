# Use the working Standard CPX path as the Banked restoration baseline

Subject: BetterCP/M Banked command extensions
Category: Historical diagnosis and compatibility
History: Proposed
Implementation: Not established
Assessment: Unassessed
Record: 28 December 2026. Owner requested historical investigation. The owner favors restoring Standard behavior for continuity and shared maintenance. The owner agreed to match duplicate-load behavior subject to compatibility. Other port details remain proposals.
Related: EDR-0050, EDR-0145, EDR-0159, EDR-0257, EDR-0325, EDR-0334, EDR-0436

## Context

The early Banked console explicitly had an empty CPX profile. Built-in PROMPT and an independently replaceable CCP later demonstrated dispatch and replacement. They did not demonstrate the Standard dynamic package path.

## Decision

Use Standard v1.4.1 cpmsim as a verified behavioral control for ordered membership, command dispatch, unload, reload and reconstruction. Match Standard's successful no-op for a duplicate load without changing existing caller behavior. Preserve the version 1 Function 176 request layout, return codes and ordering. An existing name still succeeds at capacity. Keep absent unload idempotent and preserve real error reporting. Distinguish profile membership from successful command activation. Trace and reuse the existing implementation where compatible. Keep preservation of arbitrary mutable package bytes a separate proposal. Retain the agreed cached reconstruction direction, 63K TPA, 62K fallback and 512-byte fixed MMS ceiling.

## Alternatives

Reinstating Standard CPX.COM alone would expose misleading success. Treating the PR #85 experimental v1 carrier loader as release support would miss the checked v2 carrier in the Standard kit. Replacing the entire subsystem would discard useful prior work.

## Reason

Standard has a working implementation and prior tests. Reusing compatible code and running the same behavioral tests in both editions should reduce future divergence. A separate copy of the implementation would still require two sets of fixes.

Function 176 returns zero on both a successful Standard mutation and an unsupported Banked call. Test the resulting inventory and selected handler before inferring support.

## Consequences

Handle banked request and result transfer, name table ownership, checked carrier loading and warm reentry explicitly. Distinguish shared behavior from implementation details. Standard accepts duplicate loads as idempotent and supports four names. The experimental eight-slot loader rejects duplicates. Preserve the established operation semantics and assess capacity separately. Standard does not establish general package-state persistence. Separate the original feature contract from enhancements before choosing a new interface.

## Evidence

See docs/engineering/2026-12-28-cpx-history.md for source history, paired tests and remaining gaps. A focused extension of Standard tools/test_cpx_control.py exercised duplicate loads in the first, middle and final positions of a full table and unloading an absent name. Each returned zero with the full table unchanged. Adding a new name at capacity returned FFh. This checks the Standard handler only. No production code was changed.
