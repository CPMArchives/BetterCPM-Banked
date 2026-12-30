# Stop a contiguous allocation run at the physical unit limit

Subject: Banked MMS allocation and rollback
Category: Correctness and capacity
History: Accepted
Implementation: Implemented
Assessment: Unassessed
Record: 30 December 2026, Banked 1.4, owner authorized corrective integration after the minimum-memory investigation, pending independent review

## Context

On disposable copies a legal MAXALLOC plus one byte request passed the gross free-space check but lacked room for the new descriptor and extent metadata. The contiguous run advanced to a bitmap page beyond the pool. The linear implementation accepted excess space. The RC path reported FAULT.

## Decision

Test a five-byte ordinal check before RUNMAP selects a page. Return to normal run completion, leaving the remaining demand to existing allocation and rollback logic. Use the actual bank count including the directory prefix for the stock RC layout. After the isolated tests the owner authorized applying these bounds to both production sources. Retain the full default profiles and existing unavailable path.

## Alternatives

A client-side MAXALLOC check cannot enforce the service contract. Ignoring the RC integrity check would hide the fault. Reserving an extra bitmap page consumes capacity. A general pre-scan duplicates planning and changes timing.

## Reason

A physical run must end at the address limit even when the request can continue elsewhere. The current rollback path can refuse an unfulfillable remainder without discarding valid objects.

## Consequences

Banked body grows by five bytes. No new fixed bytes or public calls. Relink internal labels and startup files together. The correction is on a review branch. Merge and publication remain on hold.

## Evidence

The original experiment and unnumbered candidate are in [PR 126](https://github.com/CPMArchives/BetterCPM-Banked/pull/126). Consolidate this continuation under the same candidate slug. The other minimum-memory candidates remain in that study. The new regression in src/banked/mms/rc/sweep.mac runs on both platforms via tools/build_mms_profile.py. Against released 1.4, the over-limit call returned 00h on linear and 0Dh on RC. On the corrected images the test requires 09h followed by an exact-size allocation, complete write and readback and cleanup. The integration fixture now checks the 1.4 banner and interactive ERA confirmation, preserving the subsequent absence checks. Independent assessment and physical hardware remain outstanding.
