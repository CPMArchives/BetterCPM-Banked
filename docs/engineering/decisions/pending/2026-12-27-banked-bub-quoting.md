# Compare BUB string literals and CP/M command text

Subject: BetterCP/M Banked BUB quoting and escaping
Category: Language feasibility
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Implementer comparison for owner review. No spelling, expansion order or command interface change approved.
Related: EDR-0063, EDR-0095, EDR-0322

## Context

Quotes have two jobs. They can mark the boundaries of a BUB value or be characters that an existing CP/M program expects to receive. Banked multiple-command handling uses double quotes to protect semicolons. The current ECHO path displays those quotes. The shared CCP constructs ordinary transient tails from a case-folded copy. A source string cannot promise mixed-case transmission through that path.

## Decision

Consider retaining existing command text conventions for ECHO, aliases and transient calls while using BASIC-style double quotes for BUB values. In a native string, two adjacent inner double quotes represent one literal quote. Empty quotes denote an empty string. Apostrophes, semicolons, flow words and continuation punctuation inside a string are data. Keep the apostrophe comment and nested block conventions in PR #101.

For comparison, give a native PRINT expression string semantics. ECHO "A B" would retain the marks while PRINT "A B" would display A B. PRINT is illustrative. Check existing program and alias names before reserving a keyword. For a transient, preserve grouping quotes in the existing command tail and let the application interpret them. This does not confer general quoted filename or argument parsing on legacy programs.

Compare expansion inside native strings using the familiar percent-name and dollar-position forms with literal strings plus explicit concatenation. For the former, test doubled percent and doubled dollar for literal introducers. Keep backslash available as ordinary text inside quotes. Identify source structure before substituting values. Expand active references only once. Substituted content must not become another BUB statement, closing keyword, comment or reference. Retain normal command dispatch and document that a receiving application may parse its own tail. Parameter syntax and whether single percent and dollar signs are legal in prose remain open.

## Alternatives

Keeping every quote is the closest match to the prompt but awkward for computing with string values. Removing all grouping quotes gives a uniform shell convention but changes ECHO and can discard argument boundaries in a flat command tail. Backslash escapes allow compact special characters but introduce another meaning for a proposed continuation character. Single-quoted raw strings compete with the standalone apostrophe comment syntax. Literal double-quoted strings with concatenation avoid escaping ordinary prices and percentages at the cost of longer messages.

## Reason

A command copied from the prompt should behave predictably in a script. String operations should let users work with the contents of a value. Keeping command text and BUB expressions distinct allows both, at the cost of teaching the distinction. A single substitution pass also prevents accidental re-expansion when a value contains syntax.

## Consequences

Before implementation, establish which stage owns each expansion and how existing aliases and variables are preserved without a second expansion. Test a missing quote before a semicolon, quoted comment markers, literal dollar and percent characters, embedded quotes, empty strings, a skipped undefined name and a substituted value containing ELSE, a semicolon and another reference. Compare output and actual tail bytes for the same command at the prompt and in BUB. Include direct and associated invocation, case folding, first and second default FCBs and length errors. Preserve SUBMIT and XSUB. No new allocation, core interface or release is selected.

## Evidence

Banked src/system/mcl-worker.inc at MC_SCAN, src/ccp/ccp.mac at CCP_DISPATCH, CCP_ECHO, CCP_UPPER and CCP_MKTAIL, and src/ccp/var.inc at V_EXPAND and VE_INSERT show the existing boundaries. See tools/check_banked_variables.py for preserved quotes and a literal percent reference through an alias. Compare src/utilities/submit.mac at SU_DOLLAR for the separate SUBMIT dialect. PRs #101 and #102 cover syntax and staging. Source and fixture review only. No BUB interpreter, execution results or independent assessment.
