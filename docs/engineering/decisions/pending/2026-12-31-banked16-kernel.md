# Keep loader verification in the kernel and measure delivery independently

Subject: Banked 1.6 kernel CRC and loader service windows
Category: Architecture
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 31 December 2026. Owner authorized continued Phase B experiments. Placement, cadence, link checks and disposition are developer choices.
Related: EDR-1167, EDR-1170, EDR-1171

## Context

PR #142 accelerated two independent checks but made the OS depend on a private command processor offset. Shorter periods without interrupt eligibility did not establish timely device service.

## Decision

Experiment with a fixed Bank 0 kernel reader entry and a pure byte update in the already resident I/O image. Keep ROM console status calls at explicit loader boundaries only. Preserve cpmsim's existing service model. Retain the original firmware vector discipline, slot ownership and fallback remapper. Treat total command time, time in the application and device-backed loader timing as different measurements.

## Alternatives

The tail of the system component collides with TCAP. The prompt buffers are live. The area immediately below the drive mask belongs to fallback remapping. Eliminate redundant selector setup and compact the reader instead. Reject a change to firmware or host polling as a product fix. A diagnostic extra host poll quantifies sensitivity.

## Reason

The kernel should not require the default CCP to check its own input. The bank mapping and instruction pointer show two large gaps inside the maximum transient's verification loops. Additional status calls inside the loader cannot cover that execution. Reference CTC delivery is still inadequate.

## Consequences

This is a disposable measurement build. The I/O path now needs an explicit CRC contract wherever a reader is built or replaced. Preserve the original input and destination checks, three banks, seven slots, both TPA limits, MMS and storage ownership. No deployment, release decision, timing guarantee or independent qualification follows.

## Evidence

[Kernel experiment and raw results](../../2026-12-31-banked16-kernel.md), [previous comparison](https://github.com/CPMArchives/BetterCPM-Banked/pull/142) and [fallback allocation](../../BANKED-TPA63.md).
