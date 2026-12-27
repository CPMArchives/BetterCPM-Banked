# Compare control escapes in BUB strings and console output

Subject: BetterCP/M Banked native BUB language
Category: String semantics and console compatibility
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Implementer study following owner selection of backslash. No control escape repertoire, spelling or output command has been approved.
Related: EDR-0095, EDR-0322

## Context

A script author may want formatted messages, individual ASCII controls or a terminal-specific byte sequence. These uses have different portability and representation requirements. The shared command sequence checker accepts printable text. The cooked console path can transform output. The user may have a BASIC console without TCAP.

## Decision

Compare a small mnemonic set with fixed-width hexadecimal escapes, BASIC-style CHR$ and a combination. Prefer testing mnemonic escapes in native double-quoted strings, with exactly two hex digits after \x for precise byte values. Consider \a for BEL, \b for BS, \t for HT, \r for CR, \n for LF and \e for ESC. In this candidate \r\n produces exactly CR LF. Compare a logical newline \n yielding CR LF against the two-byte spelling before choosing. Prefer explicit CR and LF for byte composition and a normal line ending on the proposed PRINT statement.

Decode once from literal source text only. Do not reinterpret inserted values, comments, documentation or ordinary program arguments. Do not convert a decoded byte into new syntax. Compare preserving unknown pairs with diagnosing a malformed recognized \x escape at the source location. Test case conventions and conflicts with a final continuation marker. Reserve decisions on embedded NUL and high bytes until string storage and output paths are qualified. A full byte range requires preserving lengths and rejecting incompatible destinations without truncation.

## Alternatives

Mnemonic-only handling is small and readable but cannot express every control. Hexadecimal alone is precise but makes routine formatting difficult to read. CHR$ can compute a value at run time but depends on expression and concatenation design. SUBMIT-style caret letters are familiar for controls but add another escape mechanism. Restricting escapes to PRINT initially would simplify storage but could give the same string different values in different expressions.

## Reason

Formatting belongs in the native language. Screen operations should use terminal capabilities where available. An escape byte does not imply ANSI support. Keeping control decoding out of ordinary command tails prevents a literal argument such as \temp from turning into a tab followed by emp.

## Consequences

Check resulting string length and byte values separately from displayed output. Include \r\n, repeated tabs, an escaped backslash followed by n, malformed hex, a dollar sign, NUL, 1Ah, ESC, high bytes and an inserted value containing a backslash. Verify whether control bytes affect column tracking before a tab. Include BASIC, ANSI and VT52 where available, both TPA profiles on both emulators and the 512-byte MMS limit. Do not imply raw output, binary-safe variables or a physical hardware result. No implementation is authorized by this comparison.

## Evidence

Banked tools/build_banked.py and src/banked/bdos.mac use the shared BDOS. See src/bdos/unified.mac at UB_COCHAR, UB_TAB and UB_PRINT for column tracking, eight-column tab expansion and dollar-terminated output. Compare src/ccp/ccp.mac at CCP_EDTEXT for counted character output, src/system/mcl-worker.inc at MC_TEXT for printable sequence input, and src/utilities/submit.mac at SU_CARET for the legacy dialect. See docs/user/TCAP-BANKED.md for profile differences. This is source inspection only.
