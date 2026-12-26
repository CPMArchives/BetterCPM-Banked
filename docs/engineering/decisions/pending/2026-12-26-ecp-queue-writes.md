# Recognize count-preserving SUBMIT replacement at the file adapter

Subject: Banked hybrid ECP accounting
Category: Compatibility and script limits
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Implementer follow-up to conditional hybrid accounting. No changes to the public BDOS contract are proposed.

## Context

The record count of a replacement queue can equal the expected remainder. Unmodified programs cannot announce a new launch through the experimental service.

## Decision

Invalidate the expected count after a successful make, sequential or random write, or rename into the exact A0 queue through the file adapter. Reuse zero as the invalid expectation because observation only charges nonempty queues. A cooperating post-close announcement still prepays the next observation. Keep the normal reader and unrelated file activity outside the rule.

## Alternatives

Counting every command changes ordinary script costs. Checksums cannot distinguish identical replacements. Charging each write overcounts a multi-record script. Requiring a revised SUBMIT loses compatibility with existing binaries.

## Reason

The adapter has the FCB, function and return status together. Delaying admission until a nonempty queue is read coalesces writes without a new resident flag.

## Consequences

The experiment accounts for queue publication through the covered calls. It cannot identify an out-of-band disk edit or multiple writers before one observation. An in-place write to the queue may constitute a new publication. The optional layout requires a placement check against alternative profiles.

## Evidence

See docs/engineering/evidence/2026-12-26-ecp-equal and the earlier hybrid study. Compare the historical D2 result with the corrected E1 result and unchanged ordinary and explicitly announced launches.

The three-level CONFIG profile also passed with the observer on both targets. See docs/engineering/evidence/2026-12-26-ecp-equal/association.md for the placement check and twelve interrupted queue sessions.
