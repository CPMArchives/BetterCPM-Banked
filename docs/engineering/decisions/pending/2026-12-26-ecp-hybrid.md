# Credit one announced script launch when observing the next queue

Subject: Banked extended command processing
Category: Accounting and compatibility
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Owner authorized isolated comparison with deployed MMS. The implementation and numerical limits remain experimental.

## Context

The [ownership trial](https://github.com/CPMArchives/BetterCPM-Banked/tree/0cc4893366d3d967e1d0b33390bc23723de7324d/docs/engineering/evidence/2026-12-26-ecp-ownership) found that record counts miss some real script replacements. Requiring notification alone left legacy writers outside launch accounting. Simply applying both policies charges cooperating launches twice.

## Decision

Use the previous explicit admission after successful close, and store FFh as a one-use credit in the expected-count field. The first nonempty observation consumes the credit and stores the record count minus one. A later mismatch is a new unannounced launch. A fresh typed command clears the expected count. Keep the earlier four-unit and two-level settings only as boundary tests. Compare transitions in both directions.

## Alternatives

Two separate counters would make the effective allowance depend on the writer. A separate flag would cost another byte. The decremented nonempty count cannot reach FFh. Checking the count alone cannot distinguish an equal-size replacement. Watching all filesystem traffic entails a broader integration surface.

## Reason

Charge each cooperating handoff once while retaining a bounded fallback for unknown writers. The marker lasts only until observation or reset. Test equal-count collisions explicitly alongside ordinary mixed chains.

## Consequences

The marker is a convention for a single synchronous writer. It cannot identify which producer replaced a file between notification and acquisition. A legacy replacement matching the expected count remains ambiguous. Do not equate this mechanism with exact depth for all writers. Production activation, private API discovery and defaults remain undecided.

## Evidence

[Isolated study and scope](../../evidence/2026-12-26-ecp-hybrid/README.md). The study uses the Phase F source and disposable disks. No authority to merge or release follows.
