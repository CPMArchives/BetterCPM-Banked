# Start BUB language design with structured BASIC

Subject: BetterCP/M Banked native script language
Category: Language feasibility
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. The owner accepted structured BASIC as the working model and set the usability goal. The owner subsequently required ENDIF for every IF, reversing the earlier inline exception. The owner also accepted REM and standalone apostrophe comments. The owner accepted nested block comments with an apostrophe prefix. Continuation and embedded help remain proposals. PR #100 covers naming.
Related: EDR-0080, EDR-0322

## Context

Native scripts should be readable at the CP/M prompt. Interactive command sequences and SUBMIT already give semicolons different meanings. A flow provider must recognize inactive branches without evaluating their arguments.

## Decision

The owner wants people who can use either language to prefer BUB when writing new scripts. Use ZEX as a benchmark for usability. Familiarity with ZEX alone does not determine BUB spelling. PR #102 defers ZEX delivery.

Start with structured BASIC as the working model for BUB control flow. The owner chose it because users may already recognize its conventions. Ordinary CP/M commands remain the actions in the script. This choice makes no promise to run BASIC programs.

Every IF requires a matching ENDIF, including a conditional written on one line. ELSE selects the alternate branch of the innermost open IF. Neither a semicolon nor a line ending closes an IF. The owner adopted this rule on 27 December 2026, superseding the earlier decision that single-line forms with or without ELSE omitted ENDIF. Keep inline and multiline layouts available.

In IF EXIST TEST.COM THEN TEST; ECHO Finished. ENDIF both commands belong to the true branch. In IF EXIST TEST.COM THEN TEST ENDIF; ECHO Finished. the echo is outside the conditional. Adding ELSE before ENDIF leaves preceding statements in their original branch. A program failure cannot select the alternate branch. Error handling remains a separate question.

For discussion, distinguish a block spanning lines from a single statement split across lines. A complete command can end at a newline while the IF remains open. The owner proposed accepting both underscore and backslash and allowing omission after operators. A separate example used ampersand. The implementer recommends trying the first two as equivalent standalone final tokens outside quotes and remarks, before expansion. Keep ampersand literal for now. Allow implicit joining after AND or OR only where a BUB condition expects another operand. THEN already permits a line break. An ordinary command ending with the word AND must not consume the next command. Join adjacent pieces with one space, preserve the source line numbers and reject a dangling marker. No continuation syntax or limit has been selected.

For evaluation, the implementer proposes comparing equivalent tasks. Ask a user to read an unfamiliar build script, add a branch for another source type and diagnose a missing block terminator. Observe where the user consults a manual, makes mistakes or has trouble recovering. Ask which version they would keep and why. Include the cost of typing a short command at the prompt.

For blocks, consider ELSEIF and ELSE on separate lines. Match complete keywords without regard to ASCII case. Allow indentation for readability. Keep ordinary command text in its existing command path. Ignore blank lines and full-line REM remarks before substitution. Do not generate new structural statements by substitution.

On 27 December 2026 the owner accepted REM as a remark command and a standalone apostrophe for full-line and inline BUB comments. Outside double-quoted text, the apostrophe starts a comment at the beginning of a line or after whitespace when followed by whitespace. Leave contractions, leading apostrophes in words and trailing possessives intact. This decision does not require doubling and does not change interactive ECHO.

On 27 December 2026 the owner accepted the leading apostrophe convention with nested BUB block comments. Use `'{` to open and `'}` to close. The initial layout put each delimiter on its own line apart from indentation and trailing whitespace. Only the outermost close returns to normal processing. A standalone apostrophe remains a line comment. Do not consume arbitrary apostrophe-prefixed words such as 'Tis.

The owner found COMMENT and ENDCOMMENT visually heavy. Mirrored braces with inward apostrophes offered symmetry. The selected form gives both delimiters the same recognizable prefix and leaves room for dedicated comment types. A help marker is under discussion separately.

The owner subsequently proposed comments starting midline, including nested block comments between a predicate and its operand or after THEN across physical lines. The owner confirmed that `}'` was a typo for `'}`. No spelling change was made. The owner then questioned the value of splitting an expression and illustrated two ways to put the entire comment before the statement.

The implementer now recommends allowing both layouts between complete statements. The outer opener is the first nonblank text on its line and the matching close is the last nonblank text on its line. Comment text may share either delimiter line. This keeps a predicate and its operand together without spending two extra lines on short comments. It also avoids implicitly joining pieces of an ordinary command. The earlier alternative treated an inline block as whitespace anywhere between tokens. That is more flexible but requires resuming a partially parsed statement after the comment. Placement remains under review. Keep physical line numbers for diagnostics. A standalone apostrophe consumes the rest of the physical line. Compare REM at a statement boundary with treating REM as a delimiter anywhere, which could truncate ECHO REM. Consider allowing inline help remarks while restricting automatic help extraction to the header of a script. Keep the proposed help reader and script parser consistent about nested comments.

For qualification, compare whole-line and inline markers, including in inactive branches. Skip all other text before interpreting quotes, help lines, expansions, continuation markers or flow commands. Test an outer block enclosing an already commented section. No command inside either block should run. Report stray closers, depth overflow and end of file with an unmatched opener. Preserve source line numbers. Nesting limits, storage and interaction with a pending continuation remain open.

## Alternatives

Unix shell conventions offer familiarity to shell users. C-style braces offer compact blocks at the cost of extra punctuation around CP/M commands. ZEX-style IF and FI reduce typing. Familiarity alone gives them no preference in BUB. Requiring separate physical lines for all blocks makes a one-command test take three lines. Optional ENDIF saves typing but makes a line ending significant to scope. Omitting inline ELSE avoids ambiguity but forces a block for a short two-way choice. Indentation can replace terminators but gives whitespace semantic weight. Ending the conditional at the first semicolon would leave the following ELSE unmatched in the example. Literal semicolons would pass the second command to TEST as arguments.

For continuation, compare no wrapping, a trailing backslash, a standalone underscore, implicit continuation within incomplete expressions and a hybrid. An explicit marker may collide with a literal argument. Contextual continuation avoids markers but can join a following command after a typo. Each extra marker reserves another possible final argument. Compare ECHO A & followed by DIR with a deliberately wrapped message. A join inserts a space, never a command separator. A trailing semicolon already separates statements.

An apostrophe followed by a space alone truncates The users' files. Testing only the preceding boundary truncates 'Tis. Mandatory doubling allows an apostrophe to begin a comment anywhere but can silently truncate a pasted contraction. Global pair replacement can also alter literal arguments intended for an application. Compare limiting the escape to comment positions with using a separate comment statement such as REM after a semicolon.

Repeating REM or an apostrophe avoids any block parser but takes edits on every line. REM BEGIN would reinterpret an existing remark. Paired slash-star delimiters are compact and can be restricted to whole lines. Recognizing them anywhere would also require handling literal delimiters inside command arguments. Dedicated keywords take longer to type and can collide with bare command names. Nesting permits wrapping a section that already contains comments but requires depth tracking and explicit overflow handling.

## Reason

Explicit closure costs six extra keystrokes on a short line but permits an unconditional command after ENDIF on that same line. A literal opening keyword and explicit terminator let the flow provider track nesting in a skipped block. Requiring THEN costs five characters with its preceding space but marks the end of the condition and leaves room for future syntax. For multiple commands on one line, diagnostics may also need a column.

## Consequences

Check keyword collisions with ordinary programs and aliases, quoted arguments, false branches containing missing names, unmatched clauses, and existing command length limits before adoption. Define how to distinguish a literal ELSE or ENDIF in a command tail from the alternate branch. Keep expanded commands within the limits of the selected dispatch path even if BUB reads a longer source statement. Test quoted text, an argument expanding to ELSE and nested conditions. Predicate grammar, literal separator handling, continuation and interactive flow remain open. No changes to SUBMIT, XSUB, the CCP or the dynamic CPX prerequisite.

## Evidence

Compare the shared sources src/ccp/ccp.mac at CCP_ECHO, CCP_REM and CCP_DISPATCH, src/ccp/var.inc at V_EXPAND, and src/help/MCL.HLP. See docs/user/ASSOCIATIONS.md for the limits of the current shell and handler. Banked PR #97 covers early flow dispatch. Commit 6878fdbe07ec46c3eadc4edf110d5a3bca4d94da preserves the superseded rule. No BUB implementation, runtime measurements or user preference results are claimed.
