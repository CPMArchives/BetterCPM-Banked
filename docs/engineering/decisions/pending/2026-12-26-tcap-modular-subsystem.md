# Adopt modular terminal management for Banked TCAP development

Subject: Banked TCAP Q2 and Q2.1
Category: Architecture and subsystem ownership
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 26 December 2026. BetterCP/M Banked 1.x. Owner adopted the modular architectural direction following Q1. The Q2.1 binding and packaging comparison remains an implementer proposal.

## Context

Banked 1.1 BASIC handles console bytes. Q1 found no public TCAP and MCON pair on either emulator at 62 or 63 KiB. Existing client discovery requires one provider index. The ordinary leaf SDK allows one export and excludes BIOS, BDOS, hooks and calls to other providers.

## Decision

Develop TCAP as a modular terminal-management subsystem. Preserve a usable basic console and allow incremental terminal, screen and window functionality. Keep application controls separate. Retain EDR-0108 and EDR-0269. The owner has not selected load units, memory placement, a new ABI, an RSX change or a release milestone.

For Q2.1 compare a system-managed paired monitor with a specialized loadable terminal provider. In both prototypes use one active owner of the MCON personality and matching TCAP facts and operations. Compare private placement against a loadable implementation using existing discovery where feasible. Keep character reception, buffering, delivery and raw recovery with BIOS. Use a shared renderer and avoid registry searches per character. This comparison is proposed only.

## Alternatives

Capability queries alone leave application-specific rendering and input duplication. A single compulsory implementation burdens plain consoles. Separate cooperating components allow staged qualification. Two ordinary leaves cannot meet current same-owner discovery and output constraints. A library is a useful control but cannot mediate legacy BIOS output. Broadening all RSXs adds lifecycle and nested-call obligations. Moving personality and presentation policy into BIOS couples upgrades to platform builds. Keep those Q2.1 alternatives available for comparison.

## Reason

Typed display requests and legacy byte streams must describe the same active display. Sharing a provider identity does not require putting the entire subsystem into a single binary. Separating installation from byte delivery permits a bounded output path and independent recovery.

## Consequences

Compare common, private and client costs, stack depth, per-character and span latency, install and idle replacement, stale grants, interrupted escape sequences, input preservation, redirection, warm return, unload and fallback after failure. Run maximum-size COMs while active on cpmsim and emulated RomWBW at 63 and 62 KiB. No new common allocation or compulsory bank is assumed. Do not allocate from the MMS resident budget. Virtual consoles remain deferred under EDR-0101.

## Evidence

Q1 audit and guest tests in PR #43. See df07b9a3 files src/utilities/common/tcap2.inc, sdk/banked/README.md, src/banked/monitor-switch.mac, docs/engineering/2.0-BANK-SERVICES.md and tools/model_banked_rsx.py. The model explicitly rejects split ownership. The pending 2026-12-25-mms-q9-console-boundary record assigns console reception to character services. Neither proposed implementation has passed the Q2.1 comparison.
