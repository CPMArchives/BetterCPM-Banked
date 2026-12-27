# Define BUB interpolation and script arguments

Subject: BetterCP/M Banked native scripting
Category: Language feasibility
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Owner acceptance of BUB interpolation and argument semantics. Variable types, scope, resource limits and implementation remain open.
Related: EDR-0074, EDR-0092, EDR-0093, EDR-0094, EDR-0095, EDR-0098, EDR-0293

## Context

The existing CCP expands percent names once when variables are enabled. Its alias substitution preserves the original tail. SUBMIT scans blank-separated words and consumes a single digit after a dollar sign. The family register distinguishes immediate percent expansion from planned deferred dollar names. A BUB script needs to compose messages and CP/M command lines without expanding inactive branches or interpreting inserted values as new source.

## Decision

Automatically interpolate %NAME% and positional arguments in BUB strings and command text. Support bare names in expressions and string concatenation. Preserve $NAME and $[NAME] for the separate deferred lookup design. Do not silently implement deferred evaluation as another substitution pass.

Evaluate when the selected statement runs, never when the whole script is read. Identify source structure and escapes before substitution. Insert each value once. A replacement containing a percent reference, semicolon, quote, ELSE or backslash escape must not change BUB grammar. Receiving applications still parse their own tails. Coordinate ownership with the CCP so the same reference cannot expand twice.

Use $0 for the script name, $1 onward for arguments, $10 for the tenth and $[1]0 for argument one followed by zero. Consume the full decimal position unless delimited. Use $# and ARGCOUNT for the count excluding the script. ARG$(expression) selects an argument dynamically. Use $* for the complete argument tail available to BUB, retaining spacing and quotes rather than reconstructing it from values. No fixed maximum is selected.

Group quoted words as one argument and remove grouping quotes from individual values. Preserve an explicitly empty argument as present. Referencing a missing argument or undefined variable in an evaluated statement is an error. Permit count and DEFINED guards without evaluating absent values. Do not expand inactive branches or recursively expand inserted text. Test currency and percent escaping separately. Preserve interactive rules outside BUB.

## Alternatives

Explicit interpolation reduces accidental references in prose but adds a new marker. Literal strings with concatenation make value boundaries visible but make common messages longer. Automatic interpolation keeps messages compact at the cost of escaping literal prices. A unified dollar syntax would compete with deferred names. Single-digit substitution follows SUBMIT but makes the tenth argument hard to express. Requiring brackets for every position is unambiguous but increases typing. Empty missing arguments simplify optional switches but can turn a missing filename into a broader wildcard.

## Reason

The existing prompt and SUBMIT supply familiar notation. Separate behavior for BUB can improve quoting and missing-argument diagnostics without changing either legacy language. Numeric positions and named references can be distinguished before evaluating an expression. Choosing interpolation does not settle variable lifetime or local versus session lookup.

## Consequences

Test the same script by explicit invocation and direct association. Capture actual tail bytes, case folding and quote retention. Compare blank, absent and repeated arguments, two-digit positions, stale aliases, literal percent pairs, a price, a script calling a child, a skipped undefined name, changed variables between statements and post-expansion overflow. A malformed or oversized selected command must fail before that dispatch. Bound memory and preserve both TPA profiles and MMS constraints. No new OS facility, syntax implementation or change to SUBMIT, XSUB or ZEX is authorized.

## Evidence

Banked src/ccp/var.inc at V_EXPAND and VE_INSERT, src/help/VAR.HLP and tools/check_banked_variables.py describe or exercise one-pass substitution. Compare src/utilities/submit.mac at SU_DOLLAR and SU_COPYARG, src/ccp/ccp.mac at CCP_UPPER and CCP_MKTAIL, and docs/user/ASSOCIATIONS.md. PR #103 records the escape decision. This is a source comparison without BUB execution or independent assessment.
