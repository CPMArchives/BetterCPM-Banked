# Describe physical memory separately from address views and transitions

Subject: BetterCP/M Banked Platform Interface Q1
Category: Portability architecture
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 2026-12-28, Banked development. The owner authorized specification work and the portability objective. The implementer proposes option E for discussion.

## Context

A port should isolate hardware behavior while preserving the fixed MMS ceiling of 512 bytes, 63 KiB TPA and 62 KiB fallback. The four emulator profiles disagree on what the CPU can see after a switch and what storage remains physically common.

## Decision

Propose a build-time description of physical resources, role-specific views, ownership by phase and native transitions. Permit bounded boot discovery where the configuration depends on firmware or installed RAM. Keep simple split configurations concise. No representation, universal binary, production interface or additional resident allocation has been approved.

## Alternatives

Uniform banks miss composite mappings. Fixed-size pages alone hide coupled selectors. Assembly routines alone obscure resource accounting. A general runtime interpreter adds overhead and requires the descriptors to remain accessible. Retain these options for comparison until the proposed approach is tested.

## Reason

The RomWBW services view maps one physical page twice. Cromemco can execute replicated code without sharing the underlying storage. IMSAI switches the entire low 48 KiB as one unit. These distinctions matter for instruction continuity, stack safety, DMA and RAM totals.

## Consequences

A generator and consistency checks would add build work. Native operations would still need emulator evidence. Compare unchanged cpmsim and RomWBW binaries, report all shared edits and account for every replica. The proposal keeps the existing interrupt and gateway decisions in EDR-1021 and EDR-1073 in scope for regression.

## Evidence

See docs/engineering/BANKED-PLATFORM-INTERFACE.md, the portability audit at 9ba70107 and the isolated Cromemco study in BetterCPM-Banked PR 110. The proposed model has not yet generated or qualified a platform.
