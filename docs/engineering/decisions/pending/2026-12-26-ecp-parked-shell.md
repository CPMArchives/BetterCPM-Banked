# Preserve the shell allowance while typed commands drain

Subject: Banked nested command processing
Category: Execution context and cancellation
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Implementer investigation of a counterexample in the joint trial. No public ABI or scheduling change approved.

## Context

The command source proposal selects submitted lines, pending text, one shell action and then the editor. A waiting shell has already spent part of its allowance. An independent typed command gets a fresh allowance. The initial shared counter leaked the fresh value back to the shell. Non-batch synchronization also cleared inherited script depth.

## Decision

For one outstanding published XONE request, save remaining units and script level at the first intervening typed sibling. Do not overwrite the saved pair at later siblings. Restore once when selecting the shell line, clear obsolete queue expectation and mark its pending text generated. Preserve inherited level while processing shell descendants. Check normal return and denied resolution with all shell frames present.

## Alternatives

Reordering shell work ahead of pending commands changes the earlier source priority. One global counter grants extra work or penalizes independent siblings. Running only one typed command per line avoids the test case by restricting the input grammar. A per-request ownership record costs more and remains relevant for multiple outstanding requests.

## Reason

A non-resolving ECHO isolates the leak. In the control it restores a spent unit without spending one itself. A second ECHO tests that the saved context survives more than one sibling. A prepaid queue observation belongs to the file being consumed and should not be reinstated when a shell resumes.

## Consequences

One origin byte and two saved bytes suffice for these cases. Multiple publishers, interrupted registration, stale frame ownership, emergency escape, other scripts replacing a waiting queue and task switches need additional evidence. A parked pair does not by itself establish caller identity.

## Evidence

[Controls and repeated guest scenarios](../../evidence/2026-12-26-ecp-shell-mms/README.md) and [command selection proposal](../../evidence/2026-12-25-shell-contract/README.md). This record refines the conditional accounting direction for the tested case.
