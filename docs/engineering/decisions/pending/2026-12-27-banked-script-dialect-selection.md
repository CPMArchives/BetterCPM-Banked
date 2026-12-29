# Select a script dialect by its configured extension

Subject: BetterCP/M Banked script source selection
Category: Command compatibility
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Implementer proposal for discussion following an owner question. The subsequent owner selection of BUB is recorded separately in 2026-12-27-banked-bub-name.md.
Related: EDR-0699, EDR-0816, EDR-0975

## Context

Banked 1.3 reserves script entries for SUB and ZEX. XSUB supplies application input from the SUBMIT queue. It does not require a distinct source dialect. A native script type would need argument passing and execution context that ordinary document associations do not provide.

## Decision

For review, let existing lookup select the file and its configured handler. Keep SUB on the legacy path and ZEX available for a compatible interpreter. Consider an optional native version declaration for BUB scripts. Do not require headers in legacy files, infer a dialect from commands or retry a failed script under another interpreter. If a native declaration is unsupported, stop before executing the first command.

## Alternatives

A mandatory header is self-describing but changes existing files. A header that overrides the suffix can make direct invocation disagree with explicit SUBMIT. Content scanning cannot reliably distinguish shared commands and parameters. An explicit interpreter can handle exceptional filenames if its calling convention permits.

## Reason

The same text can be meaningful under two dialects with different effects. ZEX treats a vertical bar as a carriage return. Guessing wrong can execute an extra command. Extension selection needs no preliminary scan.

## Consequences

Preserve existing explicit commands, COM precedence and relative ZEX and SUB search order. Decide separately whether bare names should include native files and how to preserve existing document mappings for BUB. Do not assume spare configuration bytes. Test same-stem files across PATH, disabled associations, arguments, existing mappings, queue behavior and refusal before side effects. No runtime, CPX or memory changes authorized.

## Evidence

See docs/user/ASSOCIATIONS.md, src/utilities/submit.mac and src/utilities/xsub.mac on Banked main, and The Z-System User's Guide, ZEX control command summary on page 36. PR #96 records the shared framework direction. This comparison has no new guest execution results.
