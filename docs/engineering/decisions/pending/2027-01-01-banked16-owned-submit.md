# Retain SUBMIT user ownership through result publication

Subject: Banked 1.6 default SUBMIT reader and session prototype
Category: Architecture and recovery
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 1 January 2027. The owner authorized prototyping session ownership across the borrowed-user interval. Placement, encodings and test methods are implementer experiments. Merger, publication and risk acceptance remain on hold.
Related: EDR-0861

## Context

The previous reader saved the caller in the shell. A disk Abort during Close or Delete could leave the guest at shell handoff under user zero with idle activity. An error after a real write could leave different directory states.

## Decision

Prototype one resident procedure for Open, Read, cleanup, final Close or Delete and cancellation. Mark the immediate user before borrowing user zero. Mark restoration before the one permitted restoration call. Publish a successful Close or Delete only after that call returns. Earlier reader operations return their status and clear activity. Check the marker at the shared warm boundary even without the abort latch.

## Alternatives

Leaving restoration in the reader loses it on a nonlocal exit. Retrying an interrupted mutation can affect a successor queue. Allowing an unmarked restoration retry cannot distinguish a completed call from one still outstanding.

## Reason

A single activity byte can encode the user and the phase while the call is outstanding. Warm recovery can discard the entire caller stack and stop without looking up any shell data. The cancellation path still uses the existing continuity check.

## Consequences

The experiment replaces parts of two completed startup paths and installs from the default BCP1 slot. Cold re-entry into either repurposed start stops. No public ABI, disk format, TPA limit or per-task allocation changes. Warm entry adds a guard call. Stack margin and timing remain unqualified. Interruption after the restoration marker can leave user zero selected at a hard stop. No automatic recovery, replacement shell or hardware approval follows.

## Evidence

The [prototype report and evidence](../../../../tools/audit16/owned/README.md) and accompanying assembly record the fixture and results. The predecessor is draft PR 157 at af6e0c3f. Independent assessment remains open.
