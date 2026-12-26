# Start RomWBW reception before inspecting application memory

Subject: BetterCP/M Banked 1.1, MMS 1.0 entry on RomWBW
Category: Interrupt handling
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Implementer correction in the isolated Phase C candidate, refining the Phase B entry study.

## Context

The initial combined build lost the first four characters of a 16-byte input burst during a long owner report. The early switcher had already replaced the high application page when it inspected the operation byte. The approved interface permits a request in that page.

## Decision

Select early reception from the Function 190 number alone. After restoring the caller view and decoding, continue interruptible handling for owner reporting and bulk FILL and COPY. Close the temporary handler for other operations. Refuse an occupied entry while retaining the BIOS stack until the system exit masks interrupts.

## Alternatives

Restricting request placement breaks Q10. Waiting for the banked decoder lost input in the baseline. Reading a displaced byte to decide which path to take is unreliable.

## Reason

Function 190 is identifiable at the switcher without touching the block. Deferring the decision about continued reception avoids the unsafe read.

## Consequences

The temporary handler now runs during validation of short calls as well. Recheck early activation and system exits when changing the dispatch chain. Actual hardware still needs qualification.

## Evidence

The Phase C report and failure excerpts in tools/studies/mmsphasec show the early loss, the corrected serial streams and the measured handoff. The tests use the RCZ80_std emulator.
