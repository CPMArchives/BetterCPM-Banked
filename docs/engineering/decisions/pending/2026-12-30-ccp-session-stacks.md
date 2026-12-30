# Include both session stacks in Banked 1.5

Subject: Command environment and location
Category: Scope
History: Accepted
Implementation: In progress
Assessment: Unassessed
Record: 30 December 2026, owner direction for Banked 1.5

## Context

The [1.x roadmap](../../BANKED-1.x-ROADMAP.md) includes nested environment snapshots and independent location history. The 1.4.1 control build returned a question mark for EPUSH, EPOP, PUSH and POP. Preserving existing commands alone would omit both facilities.

## Decision

The owner includes both pairs in the consolidated Banked 1.5 programme. Trial full variable and alias table snapshots and independent drive and user pairs in the existing Bank 2 allocation. The trial depths and storage choices are implementer experiments.

## Alternatives

Deferring both stacks or adding only the environment pair would leave approved work incomplete. Allocating an RSX would reduce the guaranteed service capacity. Disk snapshots would introduce file ownership and recovery issues.

## Reason

Environment and location must be independently restorable across command processor changes and transients. The available Bank 2 gaps allow a bounded implementation without requiring MMS.

## Consequences

Test overflow, underflow, order, maximum COM, replacement, failed navigation and nested execution. Revisit scope of saved definitions and shell ownership before freezing the interface.

## Evidence

[Scope candidate](2026-12-30-banked-15-ccp.md), [1.4.1 release](https://github.com/CPMArchives/BetterCPM-Banked/releases/tag/banked-v1.4.1) and [integration findings](../../2026-12-30-ccp-integration.md).
