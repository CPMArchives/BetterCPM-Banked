# Preserve the SUBMIT file outcome before detaching the command processor

Subject: Banked 1.6 session cancellation and load-refusal messages
Category: Architecture and recovery
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 1 January 2027. The project owner commissioned a study with existing architecture constraints and separate maintenance work. The disposable test placement, tags and proposed contract are implementer experiments. No product change, risk acceptance, merger or release is authorized.
Related: EDR-0284, EDR-0699, EDR-0861, EDR-1103, EDR-1167, EDR-1173

## Context

The refusal adapter reads two strings in the retained shell. Aborting an active command then calls a shell vector to delete the queue. The activity byte cannot distinguish a successful close of an unread tail from a successful deletion of the last record. Both produce an active submitted command.

## Decision

Study session ownership of the two existing messages and one named cancellation operation on the private recovery path. Preserve the producer's verified close or final-delete outcome separately from the fact that the command came from SUBMIT. Retain ownership of any borrowed user through nonlocal exit. Block new work on uncertain mutation and do not repeat deletion just because an active flag survived. Keep the existing ordering, source precedence and compatibility entries. Treat the exact encoding, placement and unavailable-shell recovery route as open.

## Alternatives

A blind delete ignores failures. Treating every FFh as fatal stops an ordinary last command. Treating FFh as absence hides storage faults. Probing by name cannot establish identity after replacement. Copying the command processor or installing a universal journal would solve a larger problem at higher cost. The disposable test overlay cannot be used for production.

## Reason

The existing reader already chooses between closing and deleting. Carrying the successful outcome avoids a redundant operation and preserves source identity. Before and after a delete, the in-memory attempt marker alone cannot distinguish different media states. Loader diagnostics can be supplied without executing a command processor.

## Consequences

The proposed state must coexist with cold queue retirement, key cancellation, nested sources, XSUB, associations and replacement processors. A queue created after the original was consumed requires its own ownership decision. The study does not grant permission to delete it. A safe stop is insufficient for restoring a usable session. No new bank, slot, memory reservation, public interface, task mechanism or release decision follows.

## Evidence

[Study and limitations](../../2027-01-01-banked16-settlement.md) and [experiment](../../../../tools/audit16/settlement/README.md). Development parent 031ef732bf6476eb73d6e5a71ce1cb31de8c9907. Corrected comparison media use the separate 15025239a52890595104f8063cd0a9e5e1f5dda0 maintenance control. This is developer evidence only.
