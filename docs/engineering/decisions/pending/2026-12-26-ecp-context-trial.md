# Compare charging resolver attempts and script launches

Subject: Banked extended command processing
Category: Command execution limits
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Implementer comparison under the approved context investigation. Charging rules and numerical defaults await owner review.

## Context

The [accepted direction](2026-12-26-ecp-contract-direction.md) requires inherited limits. A fresh dispatch can represent either an independent request or a continuation of a generated chain. The existing SUBMIT queue does not provide a caller stack.

## Decision

Compare two private implementations using a common editor reset, four units of work and two cooperating script levels. Charge eligible resolver attempts in both. In B also charge each cooperating SUBMIT at handoff. Use a three-byte context and a read query that leaves the command tail intact. Use finite chains with a visible marker beyond the limit and retain the preceding cancellation and expansion tests.

## Alternatives

Resetting on every warm boot lets a generated chain renew itself. Charging only fallback attempts in A leaves more capacity for ordinary siblings. Charging all script starts in B bounds more automatic work but charges a directly typed SUBMIT too. Explicit ownership for independent siblings needs a further comparison. A complete script return stack exceeds this trial's scope.

## Reason

A shared counter survives the transition from a resolver to a queued command. A separate depth check still works when few attempts have been charged. Low limits expose differences in short, bounded guest tests. The four-frame shell stress fixture preserves comparability with the previous study.

## Consequences

Prefer testing B with separate allowances for directly typed siblings and shared limits for generated work. A new allowance for every submitted line would reopen the original problem. Legacy SUBMIT bypasses the launch notification. No general script cycle guarantee follows. Per-task ownership, shell recovery, interruption at publication and integration with associations remain open.

## Evidence

[Trial and guest results](../../evidence/2026-12-26-ecp-context/README.md). The private selector and experimental memory slot do not reserve a public interface or production space.
