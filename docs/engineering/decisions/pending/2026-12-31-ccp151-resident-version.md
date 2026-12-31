# Stamp and check both Banked version-reporting paths

Subject: Banked 1.5.1 package assembly
Category: Release engineering
History: Experimental
Implementation: Implemented
Assessment: Unassessed
Record: 31 December 2026, implementer correction within the authorized 1.5.1 development build. Independent assessment pending.

## Context

EDR-1172 recorded the 1.5 practice of stamping VER.COM and BANKED.TXT. A trial of that procedure on the maintenance build left bare VER reporting 1.4.1. RCP.CPX answers bare VER directly. VER with options uses VER.COM.

## Decision

Include the resident RCP version label in the fixed-length packaging pass. Verify the original RCP identity, image checksum and carrier CRC. Change the version label, recalculate both integrity fields and preserve the binding, offsets and padding. Test bare VER and VER /V from the packaged media. Keep the unstamped build manifest separate from archive provenance.

## Alternatives

Rebuilding the entire earlier input kit would change the comparison base. Leaving bare VER unchanged would misidentify installed media.

## Reason

The two commands should agree on the running distribution. The existing packaging step is the point where release-specific identity is applied to matching images.

## Consequences

RCP.CPX is now a third changed A0 file. Independently account for the changes and check startup reconstruction and both version paths. No change to CPX semantics, checks on load, firmware or the permitted memory ranges is intended.

## Evidence

[Packaging](../../../../packaging/banked-1.5.1/pack.py), [archive checks](../../../../packaging/banked-1.5.1/verify.py), [boot checks](../../../../packaging/banked-1.5.1/boot.py) and [resident VER source](../../../../tools/banked_cpx.py).
