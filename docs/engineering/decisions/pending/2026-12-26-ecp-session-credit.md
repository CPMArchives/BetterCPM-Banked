# Check admission and session before restoring a shell allowance

Subject: Banked ECP and nested shell cancellation
Category: Command accounting and recovery
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Owner authorized the PR #58 coexistence and interruption trial. Implementer correction to the PR #63 experimental hook.

## Context

The earlier parked pair survived a matching close if another producer ran before editor entry. In JNEST followed by CANCEL and SUBMIT SPENT, cpmsim restored the cancelled chain's three units and level zero over the successor's one unit and level one. The resulting PING ran beyond its allowance.

## Decision

Keep queue priority and match a saved pair against the currently resolved service ordinal and the carrier's 16-bit sequence. Recheck during intervening typed work and at restore. A mismatch prevents restoration into the successor. Test stale and duplicate closes, callback delivery across close, ordinary holds and explicit recovery after transient termination.

## Alternatives

Clearing on every typed command loses the original chain. Editor-only reset failed the control. An ordinal alone identifies multiple consecutive sessions. A sequence alone recurs on a new admission. An automatic reaper needs an independent indication of abandonment because a legitimate handoff also returns through warm boot.

## Reason

The private manager already distinguishes sessions. Keeping the additional key in Bank 0 leaves both frame storage and the fixed MMS slot intact.

## Consequences

Three additional key bytes and extra gate reads are required. The trial assumes a unique admission ordinal within the boot and a cooperating client. A caller must identify and close an abandoned session. The experiment grants no production authority to a caller that merely knows these values.

## Evidence

See docs/engineering/evidence/2026-12-26-ecp-session for the unbound and bound tests, guest returns and image comparisons. Related experiments are PRs #58 and #63. Physical machines, sequence rollover and asynchronous preemption remain outside the trial.
