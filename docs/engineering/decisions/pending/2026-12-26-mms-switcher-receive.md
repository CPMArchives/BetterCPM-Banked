# Receive on the system side of the first switcher transition

Subject: BetterCP/M Banked 1.1 RCZ80_std switcher with cpmsim regression controls
Category: Interrupt routing and memory ownership
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner requested immediate switcher activation tests. Implementer selected the system-page prototype and phase sweep.

## Context

The first upper-page change hides the resident application-side receiver. Enabling interrupts immediately on the caller stack could overwrite caller memory.

## Decision

Experiment with a page 63 entry at FD8Ch. Filter selected BDOS 190 requests, save SP, select the exchange stack, then arm IM2. Receive into the existing queue through a temporary window. Mask before restoring SP, preserve AF and let the validation bridge resume the same cursor.

## Alternatives

The accepted validation baseline loses early input. Literal first-instruction EI would expose the caller stack and lose the vector on remap. A separate queue would need a merge and more storage. The first trial clobbered AF on return and failed startup. Discard that variant.

## Reason

The system-side path runs before ordinary dispatch and can use the exchange stack while leaving the public jump table intact.

## Consequences

The study occupies 155 additional bytes of existing system-page space outside the fixed MMS slot. It assumes page 62 in the middle window, no nested service and a known vector. Qualify space ownership, interrupted routing, stack depth and the masked handoff before adoption.

## Evidence

See 2026-12-26-mms-validation-baseline and tools/studies/mmsirqswitch. Ten completed emulator boots, 135/135 staggered characters and two rejected requests. No hardware qualification.
