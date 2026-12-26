# Separate caller, handler and file locations for associated launches

Subject: Banked legacy application launch context
Category: Compatibility and lifetime
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 26 December 2026. Study author recommendation for discussion. Owner approval of hybrid lookup does not decide launch context.

## Context

A command issued in B4 may launch A0:WS.COM for a document in D7. A conventional FCB names a drive but no user area. Entering the program in A0, B4 or D7 changes how it finds relative files and where it may create output.

## Decision

Propose resolving the handler and input separately before changing context. Preserve the caller location when the handler can represent the selected file exactly. For an ordinary drive-aware handler, pass a drive-qualified filename and temporarily select the file user if needed. For handlers that require local names, temporarily select the file drive and user. Allow extended syntax only for verified handlers. Refuse an unrepresentable or inaccessible selection. No automatic retry in another context.

Keep the saved caller location and pending restoration outside transient memory. Restore before the next command or parent resume on normal exit, warm return, cancellation or failure. Check volume identity and use a diagnostic recovery path if restoration is impossible. Cold boot must discard stale state. Limit restoration to launch-owned changes and leave globally shared settings alone. Treat script source access separately from the working area of submitted commands.

## Alternatives

Caller-only execution is a useful conservative restriction but cannot generally address other user areas. Always changing to the document directory redirects relative access. Selecting the user alone also changes relative user lookup on every drive. Copying files creates stale or divergent edits. Per-call redirection must handle temporary files, renames, searches and multiple open files. Defer it pending a concrete compatibility need.

## Reason

Preserve ordinary launch semantics where possible and accommodate differences among legacy programs without changing global BDOS behavior. Never silently open a different file with the same name.

## Consequences

Test same-name decoys, output and overlay locations, users above 15, handler load failure, cancellation, warm boot, parent return and media changes. Test original SUBMIT separately with a script in a different user area and verify where each queued command executes. No assumptions about individual WordStar or BASIC versions, protected storage availability or permanent API.

## Evidence

Banked 4dec2c0a, tools/build_banked.py native CCP extraction, src/ccp/ccp.mac CCP_LEOF and CCP_PFCB, src/banked/launch.mac RESTUSER and COMTRANSFER, src/banked/console.mac CLEAN and src/utilities/submit.mac. PR 34 tested A0 execution. PR 39 tested lookup across fixture users, not remote execution. Preserve EDR-0082, EDR-0127, EDR-0367, EDR-0370 and EDR-0699.
