# Describe physical memory separately from address views and transitions

Subject: BetterCP/M Banked Platform Interface Q1
Category: Portability architecture
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 2026-12-28, Banked development. The owner conditionally accepted Q1 option E with option A as shorthand, subject to feasibility. Q1.1 is an implementer proposal only.

## Context

A port should isolate hardware behavior while preserving the fixed MMS ceiling of 512 bytes, 63 KiB TPA and 62 KiB fallback. The four emulator profiles disagree on what the CPU can see after a switch and what storage remains physically common.

## Decision

Conditionally adopt a build-time description of physical resources, role-specific views, ownership by phase and native transitions. Permit bounded boot discovery where the configuration depends on firmware or installed RAM. Expand conventional split-bank shorthand into that model. For Q1.1, consider named resources with byte ranges and repeated members. Physical identity remains distinct from register values and ownership. The owner has not selected the Q1.1 representation, a runtime ABI or a production map.

## Alternatives

Uniform banks miss composite mappings. Fixed-size pages alone hide coupled selectors. Assembly routines alone obscure resource accounting. A general runtime interpreter adds overhead and requires the descriptors to remain accessible. Retain these options for comparison until the proposed approach is tested.

For Q1.1 compare bank offsets, linear byte addresses, fixed frames and opaque handles. Each remains useful as a native binding. None alone guarantees that different references to the same physical bytes are counted once.

## Reason

The RomWBW services view maps one physical page twice. Cromemco can execute replicated code without sharing the underlying storage. IMSAI switches the entire low 48 KiB as one unit. These distinctions matter for instruction continuity, stack safety, DMA and RAM totals.

## Consequences

A generator and consistency checks would add build work. Native operations would still need emulator evidence. Compare unchanged cpmsim and RomWBW binaries, report all shared edits and account for every replica. The proposal keeps the existing interrupt and gateway decisions in EDR-1021 and EDR-1073 in scope for regression.

## Evidence

See docs/engineering/BANKED-PLATFORM-INTERFACE.md, the portability audit at 9ba70107 and the isolated Cromemco study in BetterCPM-Banked PR 110. The Q1.1 examples in the specification are paper checks only. Preserve physical ownership checks under EDR-1027. The model has not yet generated or qualified a platform.
