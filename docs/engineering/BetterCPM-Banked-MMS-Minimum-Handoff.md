# MMS handoff — compatibility without a pool and minimum RAM for full service

29 December 2026 · BetterCP/M Banked · For the Memory Management thread

**Determine the smallest implementation that answers existing MMS clients safely when no memory can be allocated, and measure how much physical RAM a machine actually needs to run the full allocator.** Investigate both questions together. The owner has authorized experimental work and qualification. Keep shipping images unchanged.

Start from [Banked main at f4a66c59](https://github.com/CPMArchives/BetterCPM-Banked/tree/f4a66c59be1e3c811e97d641c0565509961434fb). Reconcile any newer changes before testing. Use the [interface specification](../../specifications/MMS-Q10-INTERFACE.md), [programmer guide](../programmers/MMS.md), [operator guide](../user/MMS.md) and [deployment evidence](MMS-DEPLOYMENT.md). Keep the [split CCP study](https://github.com/CPMArchives/BetterCPM-Banked/pull/119) independent. Its experimental 320-byte allocation is outside this budget.

## Why these questions belong together

Imagine the same application on a RomWBW machine with a pool and a 128 KiB TRS-80 Model 4 with every bank committed. A program that can work entirely in the TPA should be able to choose that path reliably. An application that requires extra storage should be able to explain why it cannot proceed. A compatibility stub cannot satisfy a real allocation.

The stock Model 4 is the reference case for a proposed 128 KiB core. Count two 32 KiB regions for the application and common area, one for the operating system and one for resident services. This assumes a workable mapping. It is not a qualified port. Larger machines can also have no available pool because firmware, storage or other services own the remaining banks.

## A. What does the smallest honest response cost?

1. Trace the current absent, installed-but-inactive, active-empty and active-with-space paths. Include failed startup, recovery and a pool that fills and later frees space. Record what existing clients can actually distinguish. Test the present behavior as the zero-additional-byte control.
2. Compare a minimal discovery and status handler with a zero-capacity implementation of the current request interface. Exclude allocation machinery, object and ownership tables, mapping workers and startup files wherever possible. Account for any dependency that remains. If an existing path already suffices, demonstrate it.
3. Check the existing Function 180 keyed discovery and Function 190 requests against the documented ABI. Preserve unrelated Function 180 calls and the shared BV table. Do not advertise a working allocator or a version contract the implementation cannot honor. Test existing SDK binaries unchanged. The documented 63K discovery sequence checks FD00h. Investigate 62K detection separately and report any client that cannot discover the stub safely.
4. Treat the following responses as hypotheses. Where the contract permits, return zero managed bytes, free bytes, maximum allocation and owners, and SPACE (09h) for a valid allocation with no capacity. Preserve invalid handle, selector, length, address and range errors and their precedence. Exercise all selectors, including MAP and UNMAP. Verify failed calls leave unrelated memory, mappings and stack intact. Distinguish an absent pool from damaged state. Never silently turn failed recovery into an apparently healthy empty pool.
5. Demonstrate ordinary CP/M software, an MMS-aware client with conventional fallback and a client that requires a 64 KiB object. Compare CONFIG /SHOW, STAT MEM and STAT MEM DETAIL. Show what users see on both machines. If new capability signaling is necessary, document old-client behavior and submit the proposed interface change for review before adoption.

## B. Where does full service become possible?

Use these **gross** budgets to guide the experiment. They assume an exact 128 KiB core, 32 KiB usable increments and no other reservations. Each physical page counts once.

| Total physical RAM | Spare 32 KiB banks | Gross candidate pool |
|---|---:|---:|
| 128 KiB | 0 | 0 KiB |
| 160 KiB | 1 | 32 KiB |
| 192 KiB | 2 | 64 KiB |
| 224 KiB | 3 | 96 KiB |
| 256 KiB | 4 | 128 KiB |

**256 KiB is a provisional practical target.** Find the smallest supported configuration even if it falls between rows or exceeds the table. In particular, a 64 KiB gross pool may be unable to grant a 64 KiB request after overhead. Do not make a 64 KiB allocation a prerequisite for a functioning allocator.

Report four thresholds separately for each mapping and platform.

- The smallest machine that boots the core and compatibility interface.
- The smallest pool the current unmodified installer accepts, including hard-coded bank positions and ownership requirements.
- The smallest pool on which the complete allocator can safely operate after any experimental changes. Require a successful nonzero allocation, readback, release, reuse, owner cleanup and correct behavior for every selector. Exercise grants, mapping, exhaustion, fragmentation, invalid handles and warm return. Explain any inherently unavailable operation.
- The smallest machine that grants a 64 KiB object and verifies its contents across bank boundaries. Separately report the largest contiguous mapping, the largest single allocation and the smallest configuration you would recommend for general use.

For each threshold test the next smaller configuration and explain its failure. Distinguish fixed implementation assumptions from physical constraints and from estimates. Record total physical RAM, usable address windows, firmware and disk reservations, pool size, pinned code, metadata, startup workspace, idle free bytes, MAXALLOC and peak overhead. Identify any cost displaced outside the resident area.

## Qualification and constraints

- Retain the **512-byte MMS resident ceiling**, **63K TPA (64,512 bytes)** and **62K fallback (63,488 bytes)**. Report exact linked costs for the absent, stub and full cases. Keep the 62K fallback usable even if it cannot host full MMS.
- Run cpmsim and stock RomWBW controls at plain 63K, active 63K MMS and 62K fallback. Add zero-pool and reduced-pool cases on both. Check maximum COM execution, cold and warm return, CCP/CPX reconstruction, seven optional RSX admissions, nested shells and existing non-MMS callers. Verify the full configuration still passes its normal regressions.
- Use measured platform geometry. The deployed cpmsim profile uses banks 12–15 and declines with 12 banks. RomWBW has separate firmware and MD0 ownership rules. Neither deployment proves a universal 256 KiB minimum. Do not equate a capped pool on a larger host with booting on that much physical RAM. Preserve storage ownership and use disposable media for any authorized claim tests.
- Where possible, exercise the Model 4 lower 32 KiB switching arrangement under emulation. Label a mapping model, a full machine boot and hardware verification separately. Report unsupported configurations honestly. Do not require completion of a new port to return useful results.

## Return to the integration thread

Provide a side-by-side recommendation for absent, stub and full MMS, an exact response matrix, per-platform memory ledgers, measured thresholds, reproducible build and test commands, pinned inputs and emulator transcripts. Include the first failing case below each minimum, any compatibility exceptions and a short explanation suitable for users. Say explicitly whether the 128 KiB baseline and 256 KiB recommendation hold.

Proceed autonomously through investigation, experimental implementation and testing. Follow AGENTS.md and EDR-0861. Record material decisions and submit unnumbered candidates for central consolidation. Refer changes to the public ABI, minimum hardware policy or storage ownership to the owner. No merge, release or permanent EDR assignment is authorized by this handoff.
