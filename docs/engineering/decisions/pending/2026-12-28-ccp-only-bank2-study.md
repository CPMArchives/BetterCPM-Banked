# Investigate moving only the CCP into the resident-services bank

Subject: BetterCP/M Banked command processor and service placement
Category: Memory architecture
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 2026-12-28, owner authorized a comparative feasibility study on cpmsim and RomWBW only

## Context

The default CCP has eight bytes of growth room in its current slot. The dedicated-bank experiment required borrowed storage on constrained machines and released no Bank 0 space. The service-bank audit suggests that a smaller move warrants investigation.

## Decision

Investigate placing the default CCP alone in Bank 2. Retain CPX reconstruction including RCP.CPX, all seven optional RSX admissions, the 512-byte resident MMS ceiling, 63K TPA and 62K fallback. The owner approved investigation only. The existing placement and the EDR-0257 compatibility baseline remain in effect.

## Alternatives

Keep the current layout as the control. Compare the combined CCP and CPX move in PR #116. Study the two proposed RSX layout changes separately and together. Retain the separately backed state experiment in PR #117 as an optional compatibility check.

## Reason

Leaving RCP in the reconstruction area reduces the proposed Bank 2 requirement by 8,192 bytes. Estimated aggregate space then exceeds the current CCP allocation on all six profiles after both proposed savings. No profile presently has an unassigned run large enough.

## Consequences

Sharing Bank 2 creates service reentry and scratch-lifetime risks. Moving buffers elsewhere can consume the anticipated Bank 0 gain. The receiving thread must measure those costs and preserve the original system when a change fails. No new hardware requirement, RSX contract, deployment or release is approved.

## Evidence

See the [handoff](../../BetterCPM-Banked-CCP-Only-Bank2-Handoff.md), [Bank 2 ledger](https://github.com/CPMArchives/BetterCPM-Banked/blob/fb122c0684b8b8e2bce06ff9c4645ba5a90e8fff/docs/engineering/evidence/ccpbank/services.json) and [current runtime decision](2026-12-28-banked-cpx-runtime.md). Prototype results are pending.
