# Give each program invocation its own MMS lifetime

Subject: BetterCP/M Banked MMS Q7 on cpmsim and RomWBW
Category: Ownership, lifetime and automatic release
History: Proposed
Implementation: Not established
Assessment: Unassessed
Record: 25 December 2026. Engineering recommendation for owner discussion. The project owner requested options. No Q7 policy or implementation has been approved.

## Context

The approved service set includes FREEALL, RESERVE, TRANSFER, MAP and UNMAP. The trusted prototype accepts a caller-supplied owner and reuses numbered slots. A child can end while its caller survives. An active mapping excludes ordinary cleanup calls. The warm-boot distinction in EDR-0325 matters for resident state.

## Decision

Propose an OS-assigned owner per invocation, with distinct longer-lived owners for task resources, resident instances and system facilities. A routine acting on behalf of the caller uses caller ownership by default. Preserve suspended owners. End only the departing invocation on a normal return or abort to its shell. Unwind all remaining owners belonging to a closed task. Release resident and system allocations on the responsible component's teardown. Invalidate all on cold reinitialization.

Propose exclusive ownership with controlled handoff to a live recipient. Keep task guarantees owned by the task manager. Invalidate old references on release and handoff. Consider generation-tagged handles, with wrap policy still open. Restore an abandoned mapping through a trusted recovery path before reclaiming the departing owner's active and held objects. On incomplete cleanup retain the identity and outstanding allocations for recovery. Do not reuse the identity while references remain.

## Alternatives

Manual release alone leaks on abort. One owner per task simplifies bookkeeping but retains a terminated child's objects or releases its parent's. Global warm-boot cleanup affects unrelated owners. Shared references complicate release and abandoned mapping recovery. Bare slots are small but can alias a later object belonging to the same owner.

## Reason

The OS can distinguish suspension from termination and identify which caller will resume. Tying cleanup to those events preserves suspended applications and reclaims forgotten allocations.

## Consequences

The OS needs reliable entry and exit hooks and a trusted owner context. Finalize owner reuse, handle width and wrap, transfer authorization, clearing of reused data and response to unsafe recovery before release. A generation byte per slot would cost 32 bytes if stored separately. No use of the unassigned gap is authorized. Retain the EDR-0251 study budget. Interface checks cannot prevent raw hardware access.

## Evidence

See specifications/MMS-Q6-ACCESS.md, tools/studies/mmsservices/services.mac, tools/studies/mmsmap/map.mac and tools/studies/mmsspace. The isolated studies demonstrate service mechanics only. Q7 still needs nested exit, suspended task, owner reuse, stale reference, reservation, interrupted mapping and cleanup failure tests on both profiles.
