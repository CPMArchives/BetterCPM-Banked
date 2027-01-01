# Evaluate retiring the live reader selector separately from CCP replacement

Subject: Banked 1.5.1 maintenance scope
Category: Interface
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 31 December 2026, owner requested a retirement investigation and prefers removal if feasible. The implementer selected an isolated prototype. No release authorization.

## Context

EDR-0082, EDR-0083 and EDR-0084 require the environment to survive a change of command processor and let a processor choose its command language. EDR-1155 targeted shared-session CCP replacement. EDR-1157 documented a narrower implementer experiment. The shipped 1.5 reader retains the original host and its bindings. Qualification of the reader does not demonstrate independence from that host.

## Decision

Recommend retiring the live CCP name selector, including MINI and DEFAULT, from 1.5.1. Retain the built-in reader, CPX operation, stacks and the separate offline BCP1 mechanism from EDR-1134. Keep full replacement open under the 1.6 architecture investigation in EDR-1167. This proposal does not change the installed release or select a new architecture.

## Alternatives

Withdrawing documentation or omitting MINI.CCP leaves the generic loader, its memory and the published executable interface active. Deferral to 1.6 avoids a maintenance compatibility break but extends support ambiguity. Replacing the host now would expand a maintenance correction into architectural work.

## Reason

A different acquisition routine cannot establish that an independent processor can interpret the same definitions. The demonstration merely rewrites a verb. The existing CPX facility remains available to add commands.

## Consequences

Former commands fall through to ordinary resolution. Existing scripts or third-party readers may depend on the published interface. Document the withdrawal, rebuild matched images and independently check the changed boundaries before considering a release. Revisit timing observations where the dispatch path changes.

## Evidence

[Study, replay and limitations](../../2026-12-31-ccp151-reader-retirement.md), [original scope](https://github.com/CPMArchives/BetterCPM-Banked/commit/b06417e7e21fb1f06ed250f36d8383dabdbcd694) and [first reader implementation](https://github.com/CPMArchives/BetterCPM-Banked/commit/6b53103f19bb106c2811a078769f74546928c910).
