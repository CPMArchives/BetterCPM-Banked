# Assign MMS owners on demand and reclaim memory when each lifetime ends

Subject: BetterCP/M Banked MMS Q7.1 through Q7.4, cpmsim and RomWBW
Category: Ownership, lifetime and automatic cleanup
History: Accepted
Implementation: Not established
Assessment: Unassessed
Record: 25 December 2026. The project owner approved the revised four recommendations in the sequential execution model. Q7.5 through Q7.8 remain proposals.

## Context

The earlier 2026-12-25-mms-q7-ownership proposal was narrowed after confirming the task switching deferral in EDR-0101 and EDR-0171. A sequential shell can be replaced in the TPA and later invoked again. Saved state may still be needed after the shell program has exited.

## Decision

Assign independent IDs on demand to transient invocations, longer-lived components and system facilities. BetterCP/M supplies identity implicitly. Only specific OS-managed operations may select another owner. Use caller ownership for ordinary work on behalf of a caller.

Lifetime follows ownership. Separate each shell invocation's temporary allocations from state explicitly retained for that logical shell instance. Reclaim departing owners' remaining allocations and reservations on normal exit, recoverable abort or teardown. A warm boot must preserve surviving owners. Reinitialize the pool on cold restart.

## Alternatives

Assigning IDs on every launch adds unnecessary bookkeeping for legacy applications. A general owner override risks misattribution. Separate lifetime flags can conflict with ownership. Keeping all shell allocations consumes memory the next command could use. Global warm-boot cleanup would lose persistent state.

## Reason

Programs can use extended memory without tracking identities or physical banks. Explicit retention lets a shell keep useful context while returning its disposable workspace to the pool.

## Consequences

Handle first-use ID exhaustion and preserve live identities even with no outstanding allocations. Ensure the OS can recover from abandoned mappings before reclamation. The owner registry design, shell interface, transfer rules, stale handles, mapping recovery mechanism and clearing policy remain open. No task reservations or new storage allocation are authorized.

## Evidence

See the revised proposal at 246eec24551918456e5ba6aa33e622e40fe7c15c, specifications/MMS-Q6-ACCESS.md and the sequential shell section of docs/engineering/BANKED-1.x-ROADMAP.md on Banked main. The isolated service studies exercise explicit cleanup. OS-driven lifecycle management and shell reinvocation still need qualification on both platforms.
