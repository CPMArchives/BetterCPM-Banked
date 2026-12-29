# Investigate hosting independent Standard instances under Banked

Subject: BetterCP/M Banked and Standard on cpmsim and RomWBW
Category: Platform feasibility
History: Planned
Implementation: Unimplemented
Assessment: Unassessed
Record: 2026-12-27, Banked, owner-authorized feasibility investigation only

## Context

A suspended native application and a suspended Standard system both require storage for most of a Z80 address space. Their ownership of operating system state differs. The memory image size alone cannot establish feasibility.

## Decision

The owner requested an investigation of multiple independent Standard instances hosted by Banked on cpmsim and RomWBW. Preserve the 512-byte MMS resident ceiling, native 63 KiB TPA and native 62 KiB fallback. Measure guest TPA independently. Study one active context at a time in keeping with EDR-0100 and EDR-0101. No virtual BIOS design, deployment or production change is approved.

## Alternatives

Compare native task switching, a cooperating Standard platform port and mixed native and guest sessions. Native tasks alone do not answer whether independent Standard systems can coexist. Full machine emulation and background scheduling are separate questions.

## Reason

A separate Standard environment might simplify preserving private command and BDOS state. The trade-offs include smaller guest TPAs, duplicated storage, device coordination and independent disk allocation views.

## Consequences

Distinguish preserving each host layout from successful guest operation under that layout. Verify pool lifetime, safe switching and media ownership before claiming independence. Compare unmodified deployment profiles with any experimental variants and report limits separately.

## Evidence

See docs/engineering/BetterCPM-Banked-Task-Switching-Handoff.txt, docs/engineering/MMS-DEPLOYMENT.md and docs/user/MMS.md. These document earlier questions and resource constraints. None establishes operation of two Standard guests. The Model 4 comparison in CPMArchives/BetterCPM-Banked PR #105 is background only.
