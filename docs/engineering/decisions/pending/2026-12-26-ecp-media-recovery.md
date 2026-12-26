# Cancel queued ECP work when the shell reader loses its helper

Subject: Banked shell and ECP integration
Category: Error handling
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Implementer follow-up to automatic handoff recovery. Applies to isolated emulator builds.

## Context

The native reader correction in the PR #66 assurance work refuses an unverified COM launch. The hybrid build also routes pending commands through the helper. Falling directly into the editor can leave later segments and an earlier allowance live.

## Decision

Treat failure to acquire pending work as cancellation. Reset the parked origin, cancel remaining queued work through the CCP and keep the editor available. Preserve the native fault latch and check that the next successful lookup retires the abandoned shell. Exercise the corrected reader during queued execution and at launch.

## Alternatives

Replaying after repair risks executing a command after the operator has moved on. Silently skipping one segment can run dependent work out of order. Cold boot discards unrelated state.

## Reason

The existing queue cancellation path already covers failed commands. A helper failure removes the information needed to continue shell dispatch reliably.

## Consequences

A pending chain must be resubmitted after repair. The separate three-level and four-level SDK contracts remain unchanged in this experiment.

## Evidence

See docs/engineering/evidence/2026-12-26-ecp-media. Tests use disposable emulated media and exclude physical drive faults.
