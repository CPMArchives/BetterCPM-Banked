# Bind transfers to caller-scoped recipient grants

Subject: BetterCP/M Banked MMS 1.0 interface on cpmsim and RomWBW
Category: Ownership and service permissions
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 26 December 2026. Owner delegated completion of the Q10 draft. Implementer selected these review terms. Final owner adoption and combined qualification are separate.

## Context

The earlier fixture used a writable owner byte and an unqualified destination ID. Neither identifies a live recipient reliably after reuse.

## Decision

Derive identity from the OS. Charge ALLOC and RESERVE to the effective owner. Limit FREEALL to that owner. Use a one-byte recipient grant bound to sender and live recipient, with no rebinding during the sender lifetime. Require a fresh G32 on ordinary cross-owner transfer. Restrict public held objects to QUERY and release.

## Alternatives

Raw destination IDs risk stale delivery. Wider tokens change the 11-byte format. Earlier private reservation activation conflicts with the later ordinary-object check. Prefer the latter for public 1.0.

## Reason

Separate the authority to transfer from visibility of accounting, while retaining the existing block size.

## Consequences

The OS needs a grant issuer, revocation and storage accounting. Exhausted grant names cannot be silently reused. Shell notification is separate. Qualify owner teardown and mismatches before claiming availability.

## Evidence

See specifications/MMS-Q10-INTERFACE.md and 2026-12-25-mms-q7-lifetime-approval, 2026-12-25-mms-q75-approval, tools/studies/mmsservices and the generated dispatch in mmsirqroutes.
