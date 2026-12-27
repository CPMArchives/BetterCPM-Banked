# Start BUB language design with structured BASIC

Subject: BetterCP/M Banked native script language
Category: Language feasibility
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. The owner accepted structured BASIC as the working model and set the usability goal. Specific syntax and comparison methods remain proposed. PR #100 covers naming.
Related: EDR-0080, EDR-0322

## Context

Native scripts should be readable at the CP/M prompt. Interactive command sequences and SUBMIT already give semicolons different meanings. A flow provider must recognize inactive branches without evaluating their arguments.

## Decision

The owner wants people who can use either language to prefer BUB when writing new scripts. Use ZEX as a benchmark for usability. Familiarity with ZEX alone does not determine BUB spelling. PR #102 defers ZEX delivery.

Start with structured BASIC as the working model for BUB control flow. The owner chose it because users may already recognize its conventions. Ordinary CP/M commands remain the actions in the script. This choice makes no promise to run BASIC programs and leaves the exact grammar open.

For evaluation, the implementer proposes comparing equivalent tasks. Ask a user to read an unfamiliar build script, add a branch for another source type and diagnose a missing block terminator. Observe where the user consults a manual, makes mistakes or has trouble recovering. Ask which version they would keep and why. Include the cost of typing a short command at the prompt.

Consider a line-oriented native syntax with explicit IF condition THEN, ELSEIF condition THEN, ELSE and ENDIF on separate lines. Match complete keywords without regard to ASCII case. Allow indentation for readability. Keep ordinary command text in its existing command path. Ignore blank lines and full-line REM remarks before substitution. For initial comparison, pass semicolons literally in ordinary BUB command tails. Do not generate new structural statements by substitution.

## Alternatives

Unix shell conventions offer familiarity to shell users. C-style braces offer compact blocks at the cost of extra punctuation around CP/M commands. ZEX-style IF and FI reduce typing. Familiarity alone gives them no preference in BUB. A single-line conditional saves space but needs a rule separating the expression, command tail and alternate arm. Indentation can replace terminators but gives whitespace semantic weight. Interactive semicolon splitting makes compact sequences possible but changes literal command arguments. Consider that choice separately.

## Reason

A literal opening keyword and explicit terminator let the flow provider track nesting in a skipped block. Requiring THEN costs five characters with its preceding space but marks the end of the condition and leaves room for future syntax. One statement per line makes the source line a useful diagnostic location.

## Consequences

A multi-command prompt line may need splitting when copied into a script. Check keyword collisions with ordinary programs and aliases, quoted arguments, false branches containing missing names, unmatched clauses, and existing command length limits before adoption. Predicate grammar, parameter escaping, interactive flow and acceptance of short forms remain open. No changes to SUBMIT, XSUB, the CCP or the dynamic CPX prerequisite.

## Evidence

Compare the shared sources src/ccp/ccp.mac at CCP_REM and CCP_DISPATCH, src/ccp/var.inc at V_EXPAND, and src/help/MCL.HLP. Banked PR #97 covers early flow dispatch. No BUB implementation, runtime measurements or user preference results are claimed.
