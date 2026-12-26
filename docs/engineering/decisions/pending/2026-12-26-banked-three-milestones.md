# Distinguish core, operating-environment and distribution completion

Subject: BetterCP/M Banked 1.x roadmap
Category: Requirements and direction
History: Accepted
Implementation: Implemented
Assessment: Unassessed
Record: 26 December 2026. The project owner adopted the three milestones. Implementation here refers to the roadmap revision only.

## Context

EDR-0246 separated architecture from distribution. Its architecture milestone grouped MMS with five projects that build on core services. The project needs to distinguish a stable foundation from completion of the working environment.

## Decision

Refine the architectural milestone of EDR-0246 into two stages. First establish integrated MMS, essential resource interfaces and stable memory and banking arrangements. Then demonstrate dynamic CPX, shared system information, the command environment, scripting and automatic volume management with their supporting services. Retain distribution completion as the third stage. Keep the existing release numbers and demonstrations.

## Alternatives

Keeping two milestones would leave core stability implicit. Declaring the whole architecture complete at MMS integration would omit previously required operating-environment demonstrations.

## Reason

Development of independent shells, resolvers and automation can proceed against stable interfaces while the environment and distribution mature.

## Consequences

No stage is declared complete by this decision. The six projects retain their priority and may proceed in parallel. The new core stability policy applies after the first milestone.

## Evidence

See docs/engineering/BANKED-1.x-ROADMAP.md, Completion criteria, and the earlier integrated working environment candidate. The owner approved the roadmap distinction following review of the six projects. No new runtime qualification is claimed.
