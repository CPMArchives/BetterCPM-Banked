# Fit session bookkeeping beside four ECP shell frames

Subject: Banked nested shells and ECP
Category: Experimental storage and interface
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Owner requested both depths under the 63K and 512-byte limits. Implementer chose the encoding for an isolated experiment.

## Context

The four-level carrier in PR #63 used the entire writable page. PR #58 needs offsets 2 through 4 for a sequence and callback counter. Writing these over frame one would corrupt its return name.

## Decision

Keep the three-level plain control. For four levels encode the final opaque byte of each logical 36-byte record in the high bits of its eight ASCII basename bytes. Mask those bits when the CCP builds a return command. Keep binary payload checks in the client. Preserve the packed 125-character line and the manager reservation protocol.

## Alternatives

A second allocation costs an admission and storage. Shortening the command or losing payload weakens the comparison. Restricting tests to three levels leaves the requested stress profile unanswered.

## Reason

Four bytes saved cover the three added bytes without consuming fixed MMS, TPA or queue space. The trial already uses seven-bit return names.

## Consequences

The packed client and reader must agree. Arbitrary high-bit names are outside this encoding. Neither the representation nor its carrier entry offset is an SDK commitment.

## Evidence

See docs/engineering/evidence/2026-12-26-ecp-session and PRs #58 and #63. Emulator study only. Production placement and general admission remain open.
