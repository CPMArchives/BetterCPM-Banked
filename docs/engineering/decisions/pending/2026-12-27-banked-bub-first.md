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

The owner prioritized native BUB. Initially retain the existing SUBMIT and XSUB facilities and target a separate ZEX.COM for distribution. Later aim to route SUBMIT and ZEX through BUB.COM using aliases once each compatibility mode is qualified. This sets direction only. It does not select a ZEX binary, remove legacy executables, authorize distribution or change the dynamic CPX dependency in PR #96.

## Alternatives

Developing all parsers before shipping BUB would delay the native language. Keeping separate processors remains viable if compatibility cannot be preserved. Bare aliases to BUB lose the requested dialect. Explicit mode arguments are an implementer proposal. Small compatibility launchers are another possibility for callers requiring named COM files.

## Reason

Users can continue running existing SUB files while native scripting develops. Separate interpreters allow independent testing. Explicit modes distinguish SUBMIT BUILD from ZEX BUILD even when both files have the same stem.

## Consequences

Check the chosen ZEX version, redistribution terms, environment requirements, command input, flow dependencies and memory use before packaging. Do not delay BUB design for that investigation. Preserve the legacy disk queue and optional XSUB application input. Test aliases separately from direct COM launches, startup and association handlers, including disabled aliases, same-stem files and expanded command lengths. Retain both TPA profiles and the fixed MMS limit. No switch spelling or release date is set.

## Evidence

Banked website/index.html lists SUBMIT and XSUB. See src/ccp/var.inc at V_EXPAND for first-word substitution and docs/user/ASSOCIATIONS.md for handler restrictions. The ZCPR3 Installation Manual section 1.1.3 describes assembly for that edition of ZEX. ZCPR3 The Manual, ZEX command entry, describes the monitor and command stream. Neither establishes compatibility with Banked. PR #100 covers naming. No new guest qualification is claimed.
