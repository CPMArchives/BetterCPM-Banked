# Restore caller interrupt state through platform-specific MMS exits

Subject: BetterCP/M Banked 1.1, MMS gateway on cpmsim and RomWBW
Category: Calling convention and recovery
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Implementer choice during isolated Phase B trials.

## Context

The earlier carry-based exit and page-specific bridge did not deliver the approved status and interrupt contract. A cpmsim trial at FFCFh tripped the entry stack guard. An initial RomWBW BUSY exit failed to return to the application.

## Decision

Leave the cpmsim entry stack intact. Sample IFF at the MMS stub, use FFF6h for masked returns and FE8Dh for enabled returns. On RomWBW capture state in the switcher, finish a busy refusal through the system return before using the application exit and defer bridge activation for requests on page FCh. Keep successful mappings masked through failed release attempts.

## Alternatives

Abandon the FFCFh hook and the direct BUSY jump from the system view. Always enabling interrupts on return would break callers entering masked. A permanent A2h page constraint would invalidate legal request addresses.

## Reason

A refusal must restore the correct bank and stack while leaving the active service workspace intact. The split exits use existing space within the 768-byte switcher.

## Consequences

The resident caps and TPA probes pass. Requalify the mail area, stack depths, timing and interrupted operation before production. The previous 205 T result cannot be applied to this revision without measurement.

## Evidence

See tools/studies/mmsphaseb/build.py and results.txt. The combined fixture checks both IFF entry states, an invalid release and retry, forced BUSY and a high-end owner report. It does not inject a nested hardware handler.
