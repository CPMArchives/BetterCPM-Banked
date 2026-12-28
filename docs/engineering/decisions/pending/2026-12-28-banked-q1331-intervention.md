# Require explicit operator intervention for optional legacy recovery

Subject: Banked RSX 2.0 Q1.3.3.1 console ownership
Category: Architecture
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-28, Banked 1.3 development, owner conditionally accepted D with B or C where available for isolated evaluation only

## Context

The Q1.3.3 trial consumed an application's queued lowercase a as Abort on both emulators. The owner requires compatibility for existing applications. Optional recovery must preserve the Q1.3.1 provider and the Q1.3.2 distinction between refusal and pending completion.

## Decision

Keep ordinary operation compatible. Evaluate explicit intervention (D) before offering recovery choices. Complement it with a restorable display (B) or separate operator console (C) where available. The shared-line gesture and eight-byte queue are experimental choices only. No permanent key, ABI or release change is authorized.

## Alternatives

An automatic prompt already failed the typeahead test. A display overlay alone cannot establish who supplied a response. An independent input channel requires additional platform or terminal support.

## Reason

The operator must deliberately take control before application input can affect recovery. Old programs may poll, paste or drive the console from scripts.

## Consequences

A shared byte stream cannot prove intent. Saturation may leave intervention unavailable. The study discards saved bytes on Abort to prevent replay into the command processor. This can lose typeahead and does not flush other buffers. Require evidence of independent input ownership before enabling automatic handoff to a dialog.

## Evidence

See study/legacy and study/intervention on the isolated study branch in PR #98. Native TCAP restoration and separate physical UART qualification remain open.
