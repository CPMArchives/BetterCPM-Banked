# Use the same deletion syntax for VAR and ALIAS

Subject: Command variables and shortcuts
Category: Command environment
History: Accepted
Implementation: Implemented
Assessment: Unassessed
Record: 27 December 2026, BetterCP/M Banked, owner decision during review of the interactive demo.

## Context

Banked 1.3 defines an empty variable for VAR NAME= but rejects ALIAS NAME= with a VAR diagnostic. Both commands use the same table (EDR-0064, EDR-0065 and EDR-0074).

## Decision

Use NAME= as a synonym for /D NAME in both commands. Reserve VAR /E NAME for a defined, zero-length value. Report ALIAS command errors under ALIAS. Keep the existing alias visibility rule and snapshot encoding.

## Alternatives

Keeping the old VAR syntax preserves scripts but gives identical input different meanings. Allowing empty aliases would leave no command to execute. Removing empty variables would lose a useful distinction during substitution.

## Reason

Deletion should be predictable in either command. An explicit switch preserves the ability to substitute zero characters without treating the name as undefined.

## Consequences

Scripts intending to define an empty value must use VAR /E NAME. Existing saved values need no conversion. ALIAS NAME= must leave an ordinary variable untouched.

## Evidence

The owner reproduced the misleading diagnostic with ALIAS TEXT= in the live demo. See src/ccp/var.inc and src/banked/var-file.mac for the parser and helper.

For implementation, the editor shares printable-value validation with snapshot loading and keeps temporary copy positions on the stack. This preserves the 8,694-byte linked CCP and its command buffer at 3CF8h without reducing TPA. Ordinary percent substitution still diagnoses undefined variables as VAR errors.

On disposable native cpmsim media, tools/test_cpmsim_var_alias.exp passed 61 command checks and both HELP interfaces on 62K, ordinary 63K and 63K MMS. These were implementation tests, not independent assurance.
