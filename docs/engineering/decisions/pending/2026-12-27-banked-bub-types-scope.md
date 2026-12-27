# Compare BUB variable types and scope

Subject: BetterCP/M Banked native BUB language
Category: Language feasibility
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Implementer recommendations for owner discussion. No selection of type system, storage, naming limits or syntax.
Related: EDR-0074, EDR-0076, EDR-0092, EDR-0293, EDR-0338

## Context

BUB expressions need predictable arithmetic without losing leading zeroes in file identifiers or arguments. The command environment already stores text and aliases together. Script execution must survive transient calls while isolating nested invocations. Interpolation has been accepted separately.

## Decision

For study, compare a typed script environment with the shared text environment. Prefer case-insensitive names, LET for local assignment and optional explicit declarations. Infer the type on first assignment and reject incompatible assignments thereafter. Treat an uninitialized read as an error. Consider STRING, a checked signed 32-bit INTEGER and BOOLEAN. Keep arguments and imported session data textual. Compare strict decimal conversion with implicit conversion. Prefer explicit conversion for arithmetic on text. Consider plus for two integers or two strings, with mixed operands rejected. Interpolation supplies printable text without changing a stored type.

Consider one local scope per script invocation with no new scope at IF or loop boundaries. A child receives its own argument list, sees session data and cannot implicitly read or change parent locals. Pass values explicitly. For future procedures, compare independent locals with explicit access to script state. Consider resolving local names before eligible session values in expressions and interpolation. LET always writes locally. Keep explicit VAR operations for deliberate session changes, observing alias and protection rules. Do not allow a local to obscure protected system names. Compare eight-character local names with longer locals that cannot be silently truncated on export.

## Alternatives

Strings alone simplify the session boundary but leave ambiguous comparisons. Dynamic typing permits changing a variable's type and defers detection of mistakes. Mandatory declarations catch some errors earlier but add overhead to short scripts. BASIC suffixes identify types economically but overlap dollar syntax. A 16-bit integer reduces storage and arithmetic cost but cannot hold a 63 KiB byte count as a signed value. Floating point adds code and formatting cost. A shared namespace is convenient but exposes caller state. Dynamic lookup through callers creates hidden dependencies. Explicit imports avoid collisions but add setup.

## Reason

A script can count bytes and preserve a value such as 007 without relying on contextual guesses. Isolated invocations limit accidental changes to a user's session and avoid requiring every temporary name to occupy the shared table. This is a proposed language distinction. It does not select physical storage or replace the shared object direction.

## Consequences

Check undefined and empty values, aliases with matching names, collisions with system values, numeric overflow, zero-length strings, input with leading zeroes and case folding. Test child return, cancellation, warm return, session changes and allocation failure. Compare name length and table costs, byte strings including NUL and high bytes, arithmetic code size and measured execution cost. Retain the fixed 512-byte MMS ceiling, both TPA profiles on both emulators and unchanged legacy behavior. No persistent allocation or new gateway authorized.

## Evidence

Banked src/ccp/var.inc at V_IDENT and V_EXPAND, src/banked/var-file.mac, tools/check_banked_variables.py and docs/user/SHELLS.md show the current command environment and shared shell context. PR #103 records escape decisions. PR #104 records interpolation and argument semantics. Source review only. No BUB execution or independent qualification.
