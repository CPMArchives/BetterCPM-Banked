# Cancel parked commands on a recognized script refusal

Subject: Banked extended command processing
Category: Error handling
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Implementer follow-up to the owner-authorized comparison. No production change or new public function has been approved.

## Context

The [command list proposal](../../1.3-MCL-SEMANTICS-PROPOSAL.md) distinguishes successful batch exhaustion from recognized failure. In the experimental resolver a fallback refusal cancelled the queued remainder while a depth refusal allowed a parked typed command to execute. Separate allowances do not imply that a queued command should survive an error.

## Decision

Test routing both kinds of depth refusal through the existing recognized-error paths on disposable images. On an active submission the cooperating writer signals failure through the fixture's private cancellation latch. The observer directs denial on a nonempty queue to the CCP script error path. Retain normal exhaustion and a positive success control.

## Alternatives

Continuing after all errors risks executing work that depends on a failed job. Clearing the pending list on every queue deletion also loses valid work on success. General application status inference from a warm boot is unreliable. Keep intervention specific to a recognized refusal.

## Reason

The writer's existing error path removes its new file and exits normally from the CCP's perspective. The observer's original denial follows ordinary queue exhaustion. Both know the reason for refusal while control is still local. Using that information preserves the command list distinction.

## Consequences

The trial adds ten bytes to the cooperating transient or fourteen bytes to the observer's disposable CCP hook. Its fixed offsets and private notification are fixture choices. Other producers, interruption timing and refusals outside an active batch remain unqualified. A production implementation should use a common failure policy with symbolic entry points.

## Evidence

[Before and after comparison](../../evidence/2026-12-26-ecp-ownership/README.md#cancellation-on-refusal). The follow-up uses separate 63K images and targets the changed paths. The earlier shell and expansion suite runs on the comparison images.
