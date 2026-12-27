# Name the native Banked scripting language BUB

Subject: BetterCP/M Banked native scripting
Category: Command and file naming
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Project owner naming decision for BetterCP/M Banked.
Related: EDR-0975

## Context

The native scripting language needs a recognizable command and three-character file type alongside SUBMIT and ZEX.

## Decision

Use BUB (Better SUBmit) for the native language and command, with .BUB for script files. BUILD.BUB is an example filename.

## Alternatives

BEX (Better Executive) emphasized the ZEX lineage. The earlier BAT proposal used a familiar extension that could suggest DOS batch compatibility. The owner preferred BUB.

## Reason

The name appealed to the owner. Its resemblance to SUB also makes the CP/M connection easy to remember.

## Consequences

Use BUB in future designs and examples. The name makes no promise of SUBMIT syntax compatibility. Existing SUBMIT and XSUB behavior remains unchanged. Grammar, header handling, extension dispatch, bare-name search priority and ZEX compatibility remain open. Implementation still depends on dynamic CPX qualification and authorization.

## Evidence

Banked PR #100 records the earlier BAT proposal and this subsequent naming decision. The owner selected BUB on 27 December 2026. PR #96 covers the scripting dependency. This is a naming record with no runtime changes or execution results.
