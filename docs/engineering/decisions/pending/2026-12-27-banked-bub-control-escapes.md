# Define BUB control escapes and distinguish CR from LF

Subject: BetterCP/M Banked native BUB language
Category: String semantics and console compatibility
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Owner acceptance of control escape semantics and staged expression support. Implementation and qualification remain separate.
Related: EDR-0095, EDR-0322

## Context

A script author may want formatted messages, individual ASCII controls or a terminal-specific byte sequence. These uses have different portability and representation requirements. The shared command sequence checker accepts printable text. The cooked console path can transform output. The user may have a BASIC console without TCAP.

## Decision

Use named escapes in native BUB string literals. The accepted spellings are `\a` BEL (07h), `\b` BS (08h), `\t` HT (09h), `\n` LF (0Ah), `\v` VT (0Bh), `\f` FF (0Ch), `\r` CR (0Dh) and `\e` ESC (1Bh). `\r\n` yields exactly CR followed by LF, the CP/M text newline. Use `\xNN` with exactly two hexadecimal digits for explicit byte values. Add `CHR$(expression)` with the expression evaluator for computed values. Defer decimal escapes. Omit octal escapes and leave caret notation out of the initial native dialect.

Decode once from native source literals, including those in PRINT expressions and string assignments. Do not rescan substituted values. Do not decode control escapes in ordinary CCP commands, COM argument text, interactive input outside BUB, comments or embedded help. A decoded byte cannot become new BUB syntax. Use TCAP for portable terminal operations.

Investigate embedded NUL and high-bit bytes during string representation design. The two-digit syntax does not by itself establish that all destinations can carry every byte. Handling of malformed escapes and letter case remains open.

## Alternatives

Making \n a logical newline would save typing but make \r\n generate two carriage returns and a line feed. Distinct CR and LF allow exact composition. Decimal escapes are longer than hex and octal adds a redundant notation. Mnemonic-only handling is small and readable but cannot express every control. Hexadecimal alone is precise but makes routine formatting difficult to read. CHR$ can compute a value at run time but depends on expression and concatenation design. SUBMIT-style caret letters are familiar for controls but add another escape mechanism. Restricting escapes to PRINT initially would simplify storage but could give the same string different values in different expressions.

## Reason

Formatting belongs in the native language. Screen operations should use terminal capabilities where available. An escape byte does not imply ANSI support. Keeping control decoding out of ordinary command tails prevents a literal argument such as \temp from turning into a tab followed by emp.

## Consequences

Check resulting string length and byte values separately from displayed output. Include \r\n, repeated tabs, an escaped backslash followed by n, malformed hex, a dollar sign, NUL, 1Ah, ESC, high bytes and an inserted value containing a backslash. Verify whether control bytes affect column tracking before a tab. Include BASIC, ANSI and VT52 where available, both TPA profiles on both emulators and the 512-byte MMS limit. Do not imply raw output, binary-safe variables or a physical hardware result. No implementation is authorized by this design decision.

## Evidence

Banked tools/build_banked.py and src/banked/bdos.mac use the shared BDOS. See src/bdos/unified.mac at UB_COCHAR, UB_TAB and UB_PRINT for column tracking, eight-column tab expansion and dollar-terminated output. Compare src/ccp/ccp.mac at CCP_EDTEXT for counted character output, src/system/mcl-worker.inc at MC_TEXT for printable sequence input, and src/utilities/submit.mac at SU_CARET for the legacy dialect. See docs/user/TCAP-BANKED.md for profile differences. This is source inspection only.
