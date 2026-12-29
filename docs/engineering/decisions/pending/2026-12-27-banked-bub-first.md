# Prioritize BUB and stage legacy command compatibility

Subject: BetterCP/M Banked scripting and distribution
Category: Development sequence and compatibility
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Owner direction on sequencing. Legacy delivery and migration remain subject to qualification.
Related: EDR-0699, EDR-0816, EDR-0975

## Context

Developing three dialects together would couple native language design to historical compatibility. Banked already includes SUBMIT and XSUB. An association for ZEX does not supply its interpreter.

## Decision

The owner initially considered shipping a separate ZEX.COM alongside SUBMIT and XSUB, followed by aliases to BUB.COM. On 27 December 2026 the owner narrowed current scripting work to native BUB. Continue to supply SUB files and optional application input through the existing SUBMIT.COM and XSUB.COM utilities. Defer ZEX packaging, compatibility parsers and alias migration. Native BUB does not depend on these deferred items. This sets direction only. It does not select a ZEX binary, remove legacy executables, authorize distribution or change the dynamic CPX dependency in PR #96.

## Alternatives

Developing all parsers before shipping BUB would delay the native language. Keeping separate processors remains viable if compatibility cannot be preserved. Bare aliases to BUB lose the requested dialect. Explicit mode arguments are an implementer proposal. Small compatibility launchers are another possibility for callers requiring named COM files.

## Reason

Users can continue running existing SUB files while native scripting develops. Separate interpreters allow independent testing. Explicit modes distinguish SUBMIT BUILD from ZEX BUILD even when both files have the same stem.

## Consequences

If ZEX work resumes, check the chosen version, redistribution terms, environment requirements, command input, flow dependencies and memory use before packaging. Do not delay BUB design for that investigation. Preserve the legacy disk queue and optional XSUB application input. If migration resumes, test aliases separately from direct COM launches, startup and association handlers, including disabled aliases, same-stem files and expanded command lengths. Retain both TPA profiles and the fixed MMS limit. No switch spelling or release date is set.

## Evidence

Banked website/index.html lists SUBMIT and XSUB. See src/ccp/var.inc at V_EXPAND for first-word substitution and docs/user/ASSOCIATIONS.md for handler restrictions. The ZCPR3 Installation Manual section 1.1.3 describes assembly for that edition of ZEX. ZCPR3 The Manual, ZEX command entry, describes the monitor and command stream. Neither establishes compatibility with Banked. PR #100 covers naming. No new guest qualification is claimed.
