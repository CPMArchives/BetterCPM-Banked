# Stage incoming carriers in unused service slots and separate binding from dispatch

Subject: Banked CCP-only follow-up
Category: Memory architecture
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 28 December 2026, owner authorized investigation on disposable cpmsim and RomWBW builds

## Context

The overlapping inbox experiment in PR 118 destroyed staged command bytes on rejection. The first worker needs simultaneous access to history state and command fixups.

## Decision

Test streaming into never-admitted pages, accumulating the outer checksum and admitting only after the complete input arrives. Keep the directory rollback snapshot. Test split binding by transferring system parameters to a command-side patch routine. Preserve the three core owners and EDR-0257 compatibility requirements. These are investigator experiments only.

## Alternatives

Mutating the live registry before the last record arrives complicates interrupted reads. Reusing caller memory violates its ownership. A full shadow CCP in Bank 0 cancels the intended saving.

## Reason

Each accepted member needs a fresh ordinal even on replacement. Its uncommitted page can hold that member without touching an existing service or any command bytes.

## Consequences

The receiver must bound every write before trusting a carrier. Binding must avoid patching through an address in the wrong bank. No change to production, admission policy or minimum hardware is authorized.

## Evidence

See the CCP-only study and tools/studies/ccponly. Independent assessment is pending.

The first receiver confused a compact byte length with a remaining record count. It passed the extended-only trial and failed a mixed package. Reset the continuation count explicitly for compact members and repeat from cold media. Separate pre-publication rollback tests from dispatch.

Use a temporary common bridge in a diagnostic COM to isolate service reentry. A second COM supplies the bridge and an independent code comparison after maximum TPA use. Neither owns permanent space. Keep the full Bank 0 cost until automatic warm return, complete CPX and system calls, recovery and a checked allocation work without either COM. See [follow-up](../../2026-12-28-stream-and-bind.md).
