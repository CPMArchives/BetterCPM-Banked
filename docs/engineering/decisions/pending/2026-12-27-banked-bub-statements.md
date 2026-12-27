# Start BUB language design with structured BASIC

Subject: BetterCP/M Banked native script language
Category: Language feasibility
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. The owner accepted structured BASIC as the working model and set the usability goal. The owner subsequently required ENDIF for every IF, reversing the earlier inline exception. Other syntax and comparison methods remain proposed. PR #100 covers naming.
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

For discussion, the owner suggested doubling an apostrophe to output one in BUB source. Compare mandatory escaping in Don''t with keeping ordinary contractions literal. The owner also proposed an apostrophe followed by a space as the delimiter. This preserves a leading apostrophe in 'Tis but would truncate the text in ECHO The users' files. The implementer recommends testing both boundaries together. Outside double quotes, require an apostrophe at the start of a line or after whitespace and a space immediately after it. This leaves 'comment without a space as ordinary text. Whether a following tab also qualifies remains open. If doubling is supported, recognize a pair before deciding whether a comment starts. Test a leading apostrophe in ECHO ''Tis ready. Keep substitutions out of comment recognition. This proposal does not change interactive ECHO.

## Alternatives

Unix shell conventions offer familiarity to shell users. C-style braces offer compact blocks at the cost of extra punctuation around CP/M commands. ZEX-style IF and FI reduce typing. Familiarity alone gives them no preference in BUB. Requiring separate physical lines for all blocks makes a one-command test take three lines. Optional ENDIF saves typing but makes a line ending significant to scope. Omitting inline ELSE avoids ambiguity but forces a block for a short two-way choice. Indentation can replace terminators but gives whitespace semantic weight. Ending the conditional at the first semicolon would leave the following ELSE unmatched in the example. Literal semicolons would pass the second command to TEST as arguments.

For continuation, compare no wrapping, a trailing backslash, a standalone underscore, implicit continuation within incomplete expressions and a hybrid. An explicit marker may collide with a literal argument. Contextual continuation avoids markers but can join a following command after a typo. Each extra marker reserves another possible final argument. Compare ECHO A & followed by DIR with a deliberately wrapped message. A join inserts a space, never a command separator. A trailing semicolon already separates statements.

Mandatory doubling allows an apostrophe to begin a comment anywhere but can silently truncate a pasted contraction. Global pair replacement can also alter literal arguments intended for an application. Compare limiting the escape to comment positions with using a separate comment statement such as REM after a semicolon.

## Reason

Explicit closure costs six extra keystrokes on a short line but permits an unconditional command after ENDIF on that same line. A literal opening keyword and explicit terminator let the flow provider track nesting in a skipped block. Requiring THEN costs five characters with its preceding space but marks the end of the condition and leaves room for future syntax. For multiple commands on one line, diagnostics may also need a column.

## Consequences

Check keyword collisions with ordinary programs and aliases, quoted arguments, false branches containing missing names, unmatched clauses, and existing command length limits before adoption. Define how to distinguish a literal ELSE or ENDIF in a command tail from the alternate branch. Keep expanded commands within the limits of the selected dispatch path even if BUB reads a longer source statement. Test quoted text, an argument expanding to ELSE and nested conditions. Predicate grammar, literal separator handling, continuation and interactive flow remain open. No changes to SUBMIT, XSUB, the CCP or the dynamic CPX prerequisite.

## Evidence

Compare the shared sources src/ccp/ccp.mac at CCP_ECHO, CCP_REM and CCP_DISPATCH, src/ccp/var.inc at V_EXPAND, and src/help/MCL.HLP. See docs/user/ASSOCIATIONS.md for the limits of the current shell and handler. Banked PR #97 covers early flow dispatch. Commit 6878fdbe07ec46c3eadc4edf110d5a3bca4d94da preserves the superseded rule. No BUB implementation, runtime measurements or user preference results are claimed.
