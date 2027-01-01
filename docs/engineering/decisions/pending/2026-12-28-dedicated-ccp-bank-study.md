# Reopen dedicated command bank placement for feasibility testing

Subject: BetterCP/M Banked CCP and CPX residency
Category: Memory architecture
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 2026-12-28, owner authorized a comparative study on cpmsim and RomWBW only

## Context

Bank 0 holds the default CCP in a fixed 8,704-byte window. Eight bytes remain after the checksum. The existing CPX reconstruction path can lose private changes across a full transient. A small counter experiment showed that explicit lifetime tracking works, while leaving general capacity open.

## Decision

Investigate moving the CCP and its CPXs into one dedicated 32 KiB bank. Preserve the 512-byte resident MMS ceiling, 63K TPA and 62K fallback. Keep the current reconstruction implementation as the control. The earlier Banked CPX runtime candidate remains in effect. This authorizes a feasibility study only. Deployment, minimum memory, fallback policy and any change to the EDR-0257 interface remain undecided.

## Alternatives

Compare the current shared layout, separately backed values, and dedicated residency where the machine has a suitable bank. Measure both unconditional and optional reservation costs before recommending a policy.

## Reason

A dedicated bank might permit growth, preserve package state and return part of Bank 0 to system use. Its cost depends on available banks, bank-switch geometry and the ownership of memory during boot and recovery.

## Consequences

The study must account for off-bank services, runtime pointers, nested sessions, shared-memory costs and the impact on other memory users. A successful prototype cannot by itself authorize raising the minimum configuration.

## Evidence

See the [study brief](../../BetterCPM-Banked-Dedicated-CCP-CPX-Bank-Handoff.md), the [existing runtime decision](2026-12-28-banked-cpx-runtime.md) and Banked PRs #112 and #115. No dedicated-bank qualification result exists yet.
