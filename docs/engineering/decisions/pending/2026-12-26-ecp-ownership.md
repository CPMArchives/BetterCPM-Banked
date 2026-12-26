# Compare script launch notification with queue observation

Subject: Banked extended command processing
Category: Command ownership and compatibility
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Owner authorized the comparison and separate typed-command allowances in the trial. Implementation methods and recommendations are provisional.

## Context

The [prior study](https://github.com/CPMArchives/BetterCPM-Banked/tree/983ac90b8f525ae33853a9f7641d9e5fa7ab9211/docs/engineering/evidence/2026-12-26-ecp-context) charged automatic work across an entire edited line. Unrelated typed commands could exhaust the allowance. A cooperating queue writer reported launches, while the disk SUBMIT had no such convention.

## Decision

Keep the existing four-unit and two-level test limits. Reset on successful retrieval of pending editor text in the isolated fixture. Compare explicit post-close notification against a CCP comparison of observed and expected record counts. Use identical finite scripts on both 63K platforms. Include a count collision and a renamed, unmodified SUBMIT. Retain the prior expansion and cancellation audit.

## Alternatives

Sharing a whole line was the control. Resetting every acquired command loses automatic ancestry. Counting every batch record would penalize ordinary long jobs. Monitoring queue creation through BDOS would broaden the dependencies and needs separate evaluation. Tracking name or command spelling would miss renamed producers.

## Reason

Explicit notification identifies replacement even when the record count agrees. Observing the count covers some legacy producers without modifying their programs. Equal counts can hide a real handoff. A queue can even be rewritten with the same remaining commands. Neither a matching count nor matching text establishes continuity.

## Consequences

Recommend independent allowances for known typed siblings, with inherited limits across automatic descendants. Prefer explicit notification for exact depth. Treat queue observation as a compatibility aid with incomplete depth information. A combined design must avoid double charging and must keep the fallback limit independent of producer cooperation. Production defaults, treatment of long jobs, additional pending sources, task ownership and deployment remain open.

## Evidence

[Comparison, limitations and guest transcripts](../../evidence/2026-12-26-ecp-ownership/README.md). The earlier trial required moving the pending reset from a relocated worker entry to the actual return path. The current MMS deployment is outside the pinned lab.
