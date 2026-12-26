# Prefer the 63K MMS profile for new cpmsim installations

Subject: BetterCP/M Banked cpmsim launcher after 1.3
Category: Deployment and compatibility
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Owner requested evaluation. Implementer recommendation pending owner decision.
Related: EDR-1114, EDR-1119

## Context

The ordinary 63K startup omits selectable terminals and MMS. A user following the general startup instructions cannot try the terminal demo without switching profiles. Each profile has a separate working disk and image directory.

## Decision

Propose starting new cpmsim installations with the 63K MMS disk and BASIC console. Keep explicit mms, 63 and 62 choices. Preserve returning users' ordinary working disks and make profile selection visible before changing which disk opens. Leave RomWBW unchanged.

## Alternatives

Keeping ordinary 63K as the default preserves behavior but hides the terminal demo. Changing every implicit launch to MMS could make existing files appear lost. Automatically copying disks risks mixing incompatible system files. Selecting ANSI at startup adds unrelated terminal assumptions.

## Reason

The combined profile retains the full TPA and separate RAM256 disk and provides terminal selection and extended memory on the supplied emulator.

## Consequences

Update explicit 63 quick starts alongside the launcher. Verify first launch, repeat launch, both-profile upgrades, image options and explicit fallbacks on macOS. The 1.3 tests cover Linux launcher behavior and emulator sessions. The changed default has not been tested.

## Evidence

See Banked 1.3 Start.command in the cpmsim distribution, docs/user/MMS.md, docs/user/TCAP-BANKED.md and docs/engineering/evidence/2026-12-27-banked-13/README.md. The 16-bank configuration retained 64,512 TPA bytes with 122,240 bytes initially free in the MMS pool. A 12-bank configuration declines the pool.
