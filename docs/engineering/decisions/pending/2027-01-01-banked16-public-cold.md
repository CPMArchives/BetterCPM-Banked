# Exercise public BIOS cold entry after SUBMIT installation

Subject: Banked 1.6 cold recovery with reused startup space
Category: Architecture and recovery
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 1 January 2027. The implementer chose this local qualification method for draft 161. Merger and release publication remain on hold.
Related: EDR-0861

## Context

The marker pair uses the last byte of a completed startup check. A first boot cannot demonstrate that a second boot restores the code before executing it.

## Decision

Invoke the public BIOS BOOT vector from both the prompt and a running SUBMIT job. Inspect the directory before submitting fresh work. On instrumented cpmsim also compare all three reused spans with the input image before execution.

## Alternatives

A process restart supplies fresh memory. A direct jump into retired code bypasses the public recovery route. Neither tests the intended transition.

## Reason

The same guest program can exercise the CP/M entry on both simulator families. Checking for a pending command and its queue file distinguishes disposal from replacement by the next job.

## Consequences

The results apply to the tested BIOS path and image set. They do not qualify board resets, damaged recovery media or arbitrary entry into installed services. No product code or hard stop changes.

## Evidence

The [cold return report](../../../../tools/audit16/cold/README.md) describes the runs and their limits.
