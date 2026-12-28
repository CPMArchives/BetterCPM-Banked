# Test a split command loop with paired bank gates

Subject: Banked default command processor
Category: Memory layout
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-29, Banked, owner-authorized integration study, experimental implementation choice

## Context

PR #118 demonstrated binding through a transient bridge. That bridge cannot survive a full TPA overwrite. Stock RomWBW has no spare application bank.

## Decision

Test automatic command dispatch in Bank 2 with permanent paired switch instructions and separate stacks. Keep boot compatibility, binding, the editor, system calls and reconstructed extensions in Bank 0. Stage an additional checked segment at cold start on disposable images. Keep release builds unchanged.

The owner authorized the integration study. The paired gates, checked sidecar and rotating allocation test are implementer choices. Reserve 3990h through 3ACFh for a 320-byte experimental allocation. Charge both gate copies and the checker separately. Count this as volatile storage after binding only. Preserve PR 117 as an optional, separately measured service. Investigate a direct state allocation separately before reserving it for any consumer.

## Alternatives

A fourth bank conflicts with existing allocations. A transient bridge leaves warm return unresolved. Moving every helper at once would change many more service interfaces.

## Reason

Running the loop on every command exposes return-path defects and makes it possible to measure net reusable bytes independently of the package size.

## Consequences

Matching code addresses constrain link layout. Data transfers cost switches. Check stack ownership, compatibility, state lifetime, growth and usable recovery on all six profiles before considering adoption. A split image also requires deployment and recovery policy.

## Evidence

See docs/engineering/2026-12-28-stream-and-bind.md for the baseline. See docs/engineering/2026-12-29-split-ccp.md for the integrated trial. Mixed-carrier rejection on obsolete media led to requiring the six exact PR 118 input hashes. A failed variable query after a successful expansion led to revalidating the variable directory on the second import. Neither result constitutes independent assessment.
