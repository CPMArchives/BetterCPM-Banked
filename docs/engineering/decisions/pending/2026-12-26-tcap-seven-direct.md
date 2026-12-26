# Preserve ordinary RSX capacity and direct terminal calls in Option D

Subject: Banked TCAP Q2.1.4 direct interface
Category: Architecture and qualification
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. The owner authorized autonomous qualification with the 512-byte MMS limit and 63 KiB TPA. The adapter, placement and test strategy are implementer choices within that investigation.

## Context

The first Option D experiment (#62) kept the previous personality on failed replacement. It charged S7 to the terminal and used experimental major 127. An existing client could not open it. Preserve the division of responsibility in EDR-0108 and EDR-0269 while testing whether both costs can be eliminated.

## Decision

Carry forward the single private personality with checked replacement. Project one additional provider with two service records through Function 182. Reserve the two names at ordinary package admission. Supply TCAP 2.0 and MCON 1.0 callable entries and facts in the transient view of page zero only on explicit installation. Initialize this span once during cold CCP installation. Accept an empty span or an exact recognized template and refuse any other contents before activation. Compare all 24 bytes before publishing the provider on lookup. Keep the seven ordinary service positions. Report nine providers, two exports per provider and ten total exports for this layout. Treat the addresses, internal function numbers and extra private space as experimental.

## Alternatives

The initial 1664-byte implementation in #64 copied stubs on every launch. That could overwrite unrelated state before a lookup noticed reuse. Merely assuming a zero-filled application bank also failed a cold-start probe on emulated RomWBW. The S7 experiment is smaller and avoids page-zero use but loses one ordinary service and requires a new client. A new SDK-only wrapper also leaves old clients behind. Placing entries above the COM would compete with the common gateway. A second permanent personality slot would increase the private reservation without solving direct discovery.

## Reason

One owner can serve both the portable helper and the legacy output path. A small adapter translates register inputs without exposing banked execution addresses. Returning no match after page reuse prevents a fresh lookup from publishing altered entries. Serial installation permits the installer to hold the rollback image.

## Consequences

The slot grows from 1536 to 1792 bytes including the checked installer. It ends at the linear split. The trial initializes 0040h through 0057h at cold startup and uses F7h through F9h internally. Existing zero-filled reservations are indistinguishable from free space. Verify ownership across loaders and other extensions before product integration. BASIC detachment leaves inert stubs in place. A program can still overwrite an entry after lookup. The experiment assumes trusted synchronous scratch and cannot undo display output already sent. Neither general third-party compatibility nor physical hardware behavior follows from these tests.

## Evidence

The owner.mac fixture checks the capacity report and survival of a conflicting 24-byte span across launches and refused replacement. See tools/studies/tcap7 for the isolated build, six-session procedure, memory measurements and transcript audit against 3108b466 after #57 and #60. Compare #62, docs/engineering/TCAP-Direct-ABI.md, src/utilities/common/tcap2.inc and src/banked/rsx-package.inc. This candidate is submitted for central consolidation under EDR-0861.
