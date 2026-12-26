# Require justification for additions to the stable Banked core

Subject: BetterCP/M Banked 1.x after core architectural completion
Category: Architecture and change control
History: Accepted
Implementation: Implemented
Assessment: Unassessed
Record: 26 December 2026. The project owner adopted the policy. The implementer incorporated it in the roadmap and applied the existing decision recording procedure.

## Context

New command, shell and application facilities may require common operations. Adding every facility to resident code risks exhausting limited memory and coupling applications to OS internals.

## Decision

After core completion, require proposals to add to BIOS, BDOS, resident storage or the bank switcher to explain why existing public services, a CCP, CPX, RSX or transient application cannot reasonably meet the requirement. Record the alternatives and the compatibility and memory implications of the smallest necessary core change under EDR-0861.

## Alternatives

A blanket freeze could force private workarounds even where all callers need consistent protection. Unrestricted additions risk consuming resident space for behavior that a caller could implement independently.

## Reason

A stable core supports independent extensions while preserving room for essential shared services. For example, a caller can request a mount while the storage service enforces active-volume protection.

## Consequences

Maintenance and fixes continue. Necessary additions remain possible with justification. This does not predetermine the placement of shell, association or scripting features or authorize an individual core change.

## Evidence

See docs/engineering/BANKED-1.x-ROADMAP.md, Core stability policy, and 2026-12-26-banked-three-milestones.md. The decision is a development policy with no production code change.
