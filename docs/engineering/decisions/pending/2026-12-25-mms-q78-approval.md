# Release memory without deliberately erasing its contents

Subject: BetterCP/M Banked MMS Q7.8 on cpmsim and RomWBW
Category: Memory initialization and compatibility
History: Accepted
Implementation: Not established
Assessment: Unassessed
Record: 2026-12-25. The project owner approved Option A and extending conventional memory expectations across banks.

## Context

A single user may inspect residual bytes after a program terminates. An allocator that automatically clears them interferes with this practice.

## Decision

Adopt 2026-12-25-mms-q78-no-clear. Do not deliberately initialize or erase payloads on allocation, release or termination. Preserve the retained prefix on successful RESIZE and leave additional bytes uninitialized. Callers needing defined values use FILL or write the bytes themselves. This closes the earlier clearing proposal. MMS still initializes its own bookkeeping.

## Alternatives

Mandatory clearing destroys remnants and adds work. Lazy clearing requires access tracking. Optional initialization duplicates explicit FILL. Guaranteeing retention would prevent immediate reuse.

## Reason

Preserve the opportunity for traditional post-exit inspection across banks and avoid unnecessary writes, including during Q7.7 cleanup.

## Consequences

Reuse may overwrite data immediately. No access through expired handles, stable placement, inspection interface or recovery guarantee follows. Q7.6 and Q7.7 remain in force.

## Evidence

See the proposal at d4b76b1e and tools/studies/mmsbulkfree/bulk.mac at bb562a4e. Historical POKE&GO usage informed the decision. End-to-end preservation across warm boot and inspection utility loading remains unverified.
