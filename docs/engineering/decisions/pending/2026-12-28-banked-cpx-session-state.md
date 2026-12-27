# Separate CPX session data from disposable command images

Subject: BetterCP/M Banked dynamic CPX
Category: State ownership and lifetime
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 28 December 2026. Implementer proposal for discussion following the accepted cache baseline. No state contract, storage budget or shell inheritance rule has been approved.
Related: EDR-0159, EDR-0325, EDR-0334, EDR-0436

## Context

The PR #85 cache can hide lost state until a transient overwrites it or a change in package order relocates an image. The active list preserves selection. It does not preserve a package's mutable data.

## Decision

Investigate zero saved bytes by default and an opt-in, versioned block of session data for each installed package instance. Reserve required space at admission from a common protected pool. Test committing explicit changes at a completed operation before transient handoff. Restore from the last committed state on reconstruction. Keep working pointers and scratch buffers out of that block. Treat optional MMS storage for larger requirements separately.

## Alternatives

Always restarting is sufficient for stateless commands. Fixed slots simplify accounting but waste bytes for stateless packages. Whole-image capture carries temporary data and stale pointers. Callbacks permit custom serialization but add failure paths. Mandatory MMS excludes ordinary profiles. Disk checkpoints introduce media availability and recovery concerns.

## Reason

A counter or setting should behave consistently on a cache hit and after reconstruction. The reference RCP listing explicitly rebuilds RH_ACTIVE. Copying arbitrary modified bytes could restore an obsolete address.

## Consequences

The pool and metadata compete for protected memory. An interrupted update needs a defined commit boundary. Preserve 63K and 62K operation and the 512-byte fixed MMS ceiling. Independent package removal, nested shell ownership, version mismatch, interrupted handoff and media loss need tests. The proposal makes no guarantee of cold-boot persistence or rollback of external side effects.

## Evidence

PR #85 tests cached execution, relocation and full transient overwrite. It does not test state continuity. Compare a counter across forced reloads, relocation, failed admission and interrupted updates on cpmsim and RomWBW, with and without MMS. Measure protected bytes and maximum state capacity before choosing a limit.
