# Deploy MMS through guarded startup and transient clients

Subject: BetterCP/M Banked 1.1 optional MMS builds on cpmsim and RCZ80_std
Category: Deployment and compatibility
History: Accepted
Implementation: Implemented
Assessment: Unassessed
Record: 26 December 2026. The owner adopted the Phase F policy and authorized implementation and regression in emulation. The technical choices below are the implementer's.

## Context

The Phase F study found that losing either early command left a bare prompt without a demonstrated usable startup. The fixed kernel has no spare bytes on cpmsim.

## Decision

Adopt 2026-12-26-mms-phase-f-policy. Keep RC reclamation manual and disposable, independent of CONFIG saves. Use the existing CCP allocation for a startup guard, continue normal startup on refusal and verify packaged commands. Use shared discovery and transient reporting for CONFIG and STAT. Keep application bindings caller-linked per Q10. EDR-0254 still governs ownership.

## Alternatives

Changing the fixed kernel would breach its budget. Silently continuing at the early prompt failed qualification. Automatic RC takeover risks disk contents. Permanent reporting buffers would consume space even outside the utilities.

## Reason

The CCP owns startup sequencing. Public discovery supports reporting without new service selectors or a stored active flag.

## Consequences

Early checks cost transient boot time and require matched media. Integrity checks address accidental media errors. They cannot establish trust in arbitrary replacement software. Physical timing and other firmware remain outside qualification.

## Evidence

See docs/engineering/MMS-PHASE-F.md and tools/studies/mmsphasef. The implementation campaign records subsequent findings separately.
