# Test file calls from a separate command bank

Subject: BetterCP/M Banked dynamic CCP and CPX 2.0
Category: Command processor feasibility
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 27 December 2026. Banked 1.3 laboratory builds. Implementer experiment under project takeover. No production ABI or platform minimum approved.
Related: EDR-0050, EDR-0159, EDR-0257, EDR-0258

## Context

PR #82 dispatched commands in a second bank but could only relay console output. Standard RCP follows pointers that are meaningful only in the bank that owns them.

## Decision

Test a narrow synchronous read-only relay with the existing dispatcher and reference RCP. Copy file control blocks in both directions, keep the package DMA address local and return a local snapshot of the disk parameter block. Use disposable fixed maps and the placement study bank assignments. Keep the independent replacement CCP question open.

## Alternatives

Passing raw pointers across switched memory would address different bytes. A common-memory buffer competes with the TPA. Rewriting RCP would obscure whether the existing package can make file calls. Defer production bank allocation, writes and reentrancy.

## Reason

DIR consumes the DPB and directory DMA records. TYPE needs FCB progress across record boundaries. Together they exercise more than the earlier VER and HELLO demonstration.

## Consequences

Copying and switching per byte is expensive. This trial cannot establish general binary compatibility, a stable public interface or a right to claim firmware memory. Preserve the 512-byte fixed MMS limit, 63K TPA and 62K fallback.

## Evidence

PR #82 provides the base maps and configuration limits. See docs/engineering/evidence/2026-12-27-cpx-file-relay/README.md, probe.py and results.csv. Nine emulator runs passed on the corresponding input images. The first run exposed a missing close service in the trial and the close marker subsequently caught an unintended DMA copy. Both were corrected and all nine cases rerun. No independent assessment or physical hardware results.
