# Compare BUB interpolation and script arguments

Subject: BetterCP/M Banked native scripting
Category: Language feasibility
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Implementer proposal for discussion. No choice of interpolation syntax, scope, parameter limit or calling convention approved.
Related: EDR-0074, EDR-0092, EDR-0093, EDR-0094, EDR-0095, EDR-0098, EDR-0293

## Context

The existing CCP expands percent names once when variables are enabled. Its alias substitution preserves the original tail. SUBMIT scans blank-separated words and consumes a single digit after a dollar sign. The family register distinguishes immediate percent expansion from planned deferred dollar names. A BUB script needs to compose messages and CP/M command lines without expanding inactive branches or interpreting inserted values as new source.

## Decision

For review, compare automatic interpolation in native double-quoted strings with literal strings plus concatenation and an explicit interpolated string prefix. Prefer automatic interpolation for ordinary script messages and visible percent-name and dollar-number references in command text. In BUB expressions, consider bare identifiers for values and explicit references for inserting text. Reserve dollar-name and dollar-bracket-name forms for the separate deferred design. Do not silently implement deferred evaluation as another substitution pass.

Evaluate when the selected statement runs, never when the whole script is read. Identify source structure and escapes before substitution. Insert each value once. A replacement containing a percent reference, semicolon, quote, ELSE or backslash escape must not change BUB grammar. Receiving applications still parse their own tails. Coordinate ownership with the CCP so the same reference cannot expand twice.

Compare one-digit positions, longest decimal positions and explicit delimiters. For BUB only, test $0 for the script name, $1 onward for arguments, $10 for the tenth, and $[1]0 for argument one followed by zero. The bracketed numeric spelling is a proposal distinct from deferred named lookup. Consider $# as the argument count excluding the script. Keep a literal tail distinct from rejoining parsed values. No maximum or support for forwarding is implied.

For review, group quoted words as one argument and retain explicit empty arguments. Compare returning empty for a missing position with an error or a guarded lookup. Prefer a count guard and a diagnostic for an unguarded missing position. Keep empty values distinct from undefined names. Test backslash escaping of currency and percent signs, a doubled percent for existing prompt compatibility, and prose containing an unpaired percent in a native string. Preserve interactive rules outside BUB.

## Alternatives

Explicit interpolation reduces accidental references in prose but adds a new marker. Literal strings with concatenation make value boundaries visible but make common messages longer. Automatic interpolation keeps messages compact at the cost of escaping literal prices. A unified dollar syntax would compete with deferred names. Single-digit substitution follows SUBMIT but makes the tenth argument hard to express. Requiring brackets for every position is unambiguous but increases typing. Empty missing arguments simplify optional switches but can turn a missing filename into a broader wildcard.

## Reason

The existing prompt and SUBMIT supply familiar notation. Separate behavior for BUB can improve quoting and missing-argument diagnostics without changing either legacy language. Numeric positions and named references can be distinguished before evaluating an expression. Choosing interpolation does not settle variable lifetime or local versus session lookup.

## Consequences

Test the same script by explicit invocation and direct association. Capture actual tail bytes, case folding and quote retention. Compare blank, absent and repeated arguments, two-digit positions, stale aliases, literal percent pairs, a price, a script calling a child, a skipped undefined name, changed variables between statements and post-expansion overflow. A malformed or oversized selected command must fail before that dispatch. Bound memory and preserve both TPA profiles and MMS constraints. No new OS facility, syntax implementation or change to SUBMIT, XSUB or ZEX is authorized.

## Evidence

Banked src/ccp/var.inc at V_EXPAND and VE_INSERT, src/help/VAR.HLP and tools/check_banked_variables.py describe or exercise one-pass substitution. Compare src/utilities/submit.mac at SU_DOLLAR and SU_COPYARG, src/ccp/ccp.mac at CCP_UPPER and CCP_MKTAIL, and docs/user/ASSOCIATIONS.md. PR #103 records the escape decision. This is a source comparison without BUB execution or independent assessment.
