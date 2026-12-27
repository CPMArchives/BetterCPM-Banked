# Start BUB language design with structured BASIC

Subject: BetterCP/M Banked native script language
Category: Language feasibility
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. The owner accepted structured BASIC as the working model and set the usability goal. The owner also accepted the three IF forms. Other syntax and comparison methods remain proposed. PR #100 covers naming.
Related: EDR-0080, EDR-0322

## Context

Native scripts should be readable at the CP/M prompt. Interactive command sequences and SUBMIT already give semicolons different meanings. A flow provider must recognize inactive branches without evaluating their arguments.

## Decision

The owner wants people who can use either language to prefer BUB when writing new scripts. Use ZEX as a benchmark for usability. Familiarity with ZEX alone does not determine BUB spelling. PR #102 defers ZEX delivery.

Start with structured BASIC as the working model for BUB control flow. The owner chose it because users may already recognize its conventions. Ordinary CP/M commands remain the actions in the script. This choice makes no promise to run BASIC programs.

Support IF condition THEN command and IF condition THEN command ELSE command on a single line. Neither takes ENDIF. When THEN ends the line, open a block that requires ENDIF. The owner accepted all three forms on 27 December 2026.

The owner illustrated the intended grouping with IF EXIST TEST.COM THEN TEST; ECHO Finished. ELSE ECHO Failed. The semicolon separates commands within the THEN branch. ELSE ends that list and begins the false branch. The existence test selects the branch once. Failure of a launched program cannot select the false branch. Whether execution continues after an error is a separate question.

For symmetry the implementer proposes allowing semicolon-separated commands in either branch until the matching ELSE or end of the logical line. Compare the example with a block containing TEST and ECHO Finished. on separate lines in the true branch. Check both outcomes and a warm return from TEST before the second command.

For evaluation, the implementer proposes comparing equivalent tasks. Ask a user to read an unfamiliar build script, add a branch for another source type and diagnose a missing block terminator. Observe where the user consults a manual, makes mistakes or has trouble recovering. Ask which version they would keep and why. Include the cost of typing a short command at the prompt.

For blocks, consider ELSEIF and ELSE on separate lines. Match complete keywords without regard to ASCII case. Allow indentation for readability. Keep ordinary command text in its existing command path. Ignore blank lines and full-line REM remarks before substitution. Do not generate new structural statements by substitution.

## Alternatives

Unix shell conventions offer familiarity to shell users. C-style braces offer compact blocks at the cost of extra punctuation around CP/M commands. ZEX-style IF and FI reduce typing. Familiarity alone gives them no preference in BUB. Requiring blocks everywhere simplifies parsing but makes a one-command test take three lines. Omitting inline ELSE avoids ambiguity but forces a block for a short two-way choice. Indentation can replace terminators but gives whitespace semantic weight. Ending the conditional at the first semicolon would leave the following ELSE unmatched in the example. Literal semicolons would pass the second command to TEST as arguments.

## Reason

A literal opening keyword and explicit terminator let the flow provider track nesting in a skipped block. Requiring THEN costs five characters with its preceding space but marks the end of the condition and leaves room for future syntax. For multiple commands on one line, diagnostics may also need a column.

## Consequences

Check keyword collisions with ordinary programs and aliases, quoted arguments, false branches containing missing names, unmatched clauses, and existing command length limits before adoption. Define how to distinguish a literal ELSE in a command tail from the alternate branch. Test quoted text, an argument expanding to ELSE and nested conditions. Predicate grammar, literal separator handling, continuation and interactive flow remain open. No changes to SUBMIT, XSUB, the CCP or the dynamic CPX prerequisite.

## Evidence

Compare the shared sources src/ccp/ccp.mac at CCP_REM and CCP_DISPATCH, src/ccp/var.inc at V_EXPAND, and src/help/MCL.HLP. Banked PR #97 covers early flow dispatch. No BUB implementation, runtime measurements or user preference results are claimed.
