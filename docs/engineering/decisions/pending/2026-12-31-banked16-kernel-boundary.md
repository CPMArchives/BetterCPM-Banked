# Define the kernel by obligations that survive a command

Subject: Banked 1.6 Phase C service boundaries
Category: Architecture
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 31 December 2026. The owner authorized a system-wide design study starting with the CCP. These boundaries and the proposed sequencing are developer recommendations.
Related: EDR-0317, EDR-0432, EDR-0976, EDR-1167

## Context

Placement in Bank 0 mixes application services, launch policy, recovery, data and cold staging. A component name or an address alone cannot decide what must remain callable while an application owns the TPA.

## Decision

Classify by caller, lifetime, authority over state and failure obligation. Keep application and device contracts, mapping and return safety available across command replacement. Confine command policy to a session layer. Separate the ability to invoke a live extension from the machinery that installs it. Use the released composition as the reference and check the proposed boundary with observed application calls.

## Alternatives

Treat everything below the bank split as kernel code, move all command-associated code together, or reduce the kernel to a message router. The first conflates staging and residency. The second can strand application calls. The third adds switching and failure paths before establishing a need for them.

## Reason

The same assembly unit can implement both a public contract and a private shell operation. A sound boundary lets the caller depend on the operation without importing the provider's internal layout.

## Consequences

A design review can preserve an existing implementation. Retain the three logical roles, TPA profiles, MMS ceiling, RSX admission and recovery rules. No subsystem migration, public interface change, production merger or release follows from this proposal.

## Evidence

[Service inventory and boundary tests](../../2026-12-31-banked16-kernel-boundary.md) and the [command environment experiment](https://github.com/CPMArchives/BetterCPM-Banked/pull/145). The inventory is static except where execution is explicitly reported.
