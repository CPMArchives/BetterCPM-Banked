# Correct application memory access in the R2 maintenance line

Subject: BetterCP/M Banked 1.3.1 monitor and distribution
Category: Deployment and compatibility
History: Accepted
Implementation: Implemented
Assessment: Unassessed
Record: 28 December 2026. Owner requested immediate 1.3.1 from released 1.3 R2. Transfer implementation and regression method are engineering choices.
Related: EDR-1120, EDR-1121

## Context

The interactive Banked CCP inherited single-address-space monitor commands. The private file adapter can report success while operating on system memory. GET can also reuse stale file position information.

## Decision

Retain R2 profile selection, HELP and runtime. Apply the existing Banked monitor DMA correction to this line. Consolidate shared implementation details with 2026-12-28-banked-monitor-dma.md. Keep file DMA private and clear file state after name parsing. Update the matched CCP and core together. Use 1df4f01e, the decision-only successor to c5770693.

## Alternatives

A CCP-only replacement cannot supply the profile-specific transfer bindings. Pulling in later CPX development would broaden the regression surface. Disabling the four commands would lose existing functionality.

## Reason

A matched pair keeps one CCP usable on both RomWBW layouts without increasing common memory. Independent application readback distinguishes a true transfer from a private read of the same private bytes.

## Consequences

Install new media together and cold boot. Treat earlier SAVE output as suspect. Keep the 512-byte MMS fixed budget, 63K TPA and 62K fallback. Earlier release exposure is based on source history. Actual damage varies by layout.

## Evidence

Banked banked-v1.3.1 (e1d3aae562a7ec35d5818167692a1e64bc340a98), docs/releases/EA-111-01.md and tools/check_banked_monitor.py. All three R2 factory disks reproduced exactly. Six emulator profiles passed, including repeated reads and maximum COM return. No physical hardware test.
