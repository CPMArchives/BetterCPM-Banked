# Explore embedded help for BUB scripts

Subject: BetterCP/M Banked script documentation
Category: Command interface and help lookup
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Owner requested investigation. The owner reserved `'?` for embedded help in the BUB syntax decision. Commands, source selection and implementation choices remain proposals.
Related: EDR-0156, EDR-0268, EDR-0975

## Context

A BUB author should be able to distribute a script with useful instructions in the same file. Utility help queries have a console-only contract. Script help necessarily reads a file. Command resolution and topic lookup can select different sources.

## Decision

Compare a short synopsis in BUB with a full topic in HELP using one source header. Consider full lines beginning after indentation with `'?` alone or followed by whitespace. Remove the marker and one separator, retaining further indentation. A bare marker gives a blank line. Scan the initial blank lines and comments only. Ignore nested block contents, stop at the first executable statement and treat later help lines as ordinary remarks. Never expand parameters, aliases or variables in documentation. Do not interpret semicolons, quotes, continuation markers or control statements there. Restrict display to printable text and whitespace.

For example, a header might read as follows.

```text
'? BUILD - Assemble a source file
'? Usage: BUILD name
'?
'? ## Examples
'? BUILD HELLO
```

The first nonblank line supplies the title. For the reader, supply the required Markdown title prefix internally. The plain text through the first section heading provides quick help. The full topic retains section headings. Allow a one-line header. No temporary help file should be required.

Consider BUB BUILD /? and BUILD.BUB /? for script help with a sole query argument. BUILD /? depends on normal selection of that BUB script. Do not intercept other programs. Preserve BUB /H and /HELP as utility queries, including their existing precedence if the standard contract is adopted. Keep absent, malformed or unreadable script help on a diagnostic path with no script execution.

For HELP BUILD and HELP BUILD EXAMPLES preserve existing topic precedence. On an ordinary topic miss, before index fallback, consider a read-only lookup of the script that would be selected for BUILD. Avoid presenting a shadowed script as the active command. Never launch a handler to discover its help. Extend explicit source selection with HELP /S=B7:BUILD.BUB and identify the file with /REPORT. Do not substitute another source on an explicit miss. Keep bare HELP and the existing index unchanged.

## Alternatives

Plain text alone makes quick help cheap but loses section navigation. A separate generated HLP can use the current reader unchanged but may become stale. Requiring HELP.COM for every query removes duplication but makes quick help unavailable on a minimal disk. Scanning all script files to build a menu increases I/O. Searching scripts before installed topics could hide system documentation. If matching active command resolution requires executing an extension, start with explicit source selection only.

## Reason

A bounded header allows instructions to travel with a script and remain readable at the prompt. HELP already handles named sections, navigation and source reports. Separating the two query paths protects established utility behavior. A shared extraction specification avoids different interpretations by the two readers.

## Consequences

Measure the cost of a bounded sequential scan and adapt the reader without assuming extra resident bytes. Test cpmsim and emulated RomWBW on both TPA profiles. Compare extraction for a one-line script, nested disabled help, markers in quoted arguments, malformed headers, missing help, wrong sections and conflicting names across drive/user areas. Verify existing HELP topics and index fallback, reports, cancellation, no temporary files and no changes to variables, queues or counters from executing script commands. Include a first command with an observable effect and verify it never runs for a query. Check the existing association calling convention before promising direct script queries. The 512-byte MMS ceiling and dynamic CPX dependency remain unchanged.

## Evidence

Banked src/help/HELP.HLP, src/utilities/help/help-args.inc, src/utilities/help/help-files.inc and src/utilities/help/help-render.inc document or implement current lookup and section handling. See tools/build_banked_utilities.py for Banked profile adjustments. Compare specifications/HELP-MARKDOWN.md, specifications/UTILITY-HELP.md and docs/user/ASSOCIATIONS.md. These sources do not establish BUB support. No interpreter, HELP changes or guest qualification are claimed.
