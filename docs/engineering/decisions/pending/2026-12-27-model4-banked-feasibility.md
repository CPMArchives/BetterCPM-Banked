# Evaluate Banked separately on stock and HyperMEM Model 4 systems

Subject: BetterCP/M Banked on the TRS-80 Model 4
Category: Platform feasibility
History: Planned
Implementation: Unimplemented
Assessment: Unassessed
Record: 2026-12-27, Banked, owner-directed feasibility study only

## Context

The stock 128 KiB Model 4 and a 1 MiB HyperMEM configuration differ in available RAM. Both must accommodate application memory, system services and access to the keyboard and display. No physical test system has been identified.

## Decision

The owner requested separate feasibility investigations under trs80gp with the existing 512-byte MMS resident ceiling, 63 KiB TPA objective and 62 KiB fallback on each. Emulator evidence defines the scope. Neither production support nor an adapter design has been approved.

## Alternatives

Testing only the expanded machine would leave the stock machine unanswered. Requiring physical hardware would prevent a reproducible emulator study. Neither restriction is part of the requested scope.

## Reason

Separate measurements can distinguish a shortage of physical RAM from a mapping or resident space constraint that additional RAM may leave unchanged.

## Consequences

Report all four combinations independently. Identify unavailable functionality, uncertainty and the first limiting resource. Do not infer physical compatibility from emulator results or use the fallback to claim the primary objective.

## Evidence

The trs80gp Memory section at https://48k.ca/trs80gp.html documents the stock and HyperMEM settings. The earlier gateway experiments in docs/engineering/BANKED-PLATFORM-MEMORY-AUDIT.md concern other machines. Model 4 execution evidence remains outstanding.
