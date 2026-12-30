# Stop a contiguous allocation run at the physical unit limit

Subject: Banked MMS allocation and rollback
Category: Correctness and capacity
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 30 December 2026, Banked 1.4, implementer experiment under the owner's minimum-memory investigation

## Context

On disposable copies a legal MAXALLOC plus one byte request passed the gross free-space check but lacked room for the new descriptor and extent metadata. The contiguous run advanced to a bitmap page beyond the pool. The linear implementation accepted excess space. The RC path reported FAULT.

## Decision

Test a five-byte ordinal check before RUNMAP selects a page. Return to normal run completion, leaving the remaining demand to existing allocation and rollback logic. Use the actual bank count including the directory prefix for the stock RC layout. Propose this fix for both full defaults independently of possible future small profiles.

## Alternatives

A client-side MAXALLOC check cannot enforce the service contract. Ignoring the RC integrity check would hide the fault. Reserving an extra bitmap page consumes capacity. A general pre-scan duplicates planning and changes timing.

## Reason

A physical run must end at the address limit even when the request can continue elsewhere. The current rollback path can refuse an unfulfillable remainder without discarding valid objects.

## Consequences

Banked body grows by five bytes. No new fixed bytes or public calls. Relink internal labels and startup files together. Production remains unchanged pending integration and assessment.

## Evidence

Banked 1.4 study in study/minram, especially pools.py, probe.py, extra.py and verify.py. Cold controls reproduced both failures. Repaired tests returned SPACE, accepted the exact maximum, rejected stale handles and recovered the original ledger. See the campaign report for limits.
