# Test a disk-backed CPX chain in the idle transient area

Subject: BetterCP/M Banked replaceable CCP and multiple dynamic CPX packages
Category: Placement and lifetime
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 27 December 2026. Owner requested a no-dedicated-bank feasibility study. Implementation and test choices are experimental.
Related: EDR-0014, EDR-0050, EDR-0126, EDR-0159, EDR-0257, EDR-0258, EDR-0325, EDR-0334, EDR-0436

## Context

Keeping all command images simultaneously with the application overfills the existing private system bank under the PR #82 layout. A dedicated bank works in PR #84 but ordinary RomWBW has none to spare. The requirement covers multiple dynamic extensions of different sizes.

## Decision

Test an independently installed BCP1 variant and a protected active list. Reconstruct the selected chain from real disk files in shared transient space at dispatch time. Require simultaneous execution availability, independent unload, failed-load recovery, unchanged application limits and no new physical bank. Measure the cost of reconstructing every dispatch. Keep stock firmware resources intact on ordinary RomWBW. Compare an experimental cache between consecutive handled commands. Clear its valid byte on a dispatch miss, management request and CCP reentry after a transient. This isolates the cost of reloading on every call.

## Alternatives

A permanently resident private chain exceeds the measured space with the reference package. Extra banks or mandatory MMS would change the baseline. A disk snapshot could retain state but adds writes and recovery requirements. Reclaiming application memory only at the prompt avoids those writes for disposable modules.

## Reason

The transient and the command processor execute at different times. Rebuilding pointers from names can preserve the installed set across a full program without treating stale application bytes as trusted code.

## Consequences

The experiment does not guarantee persistent mutable package state, a production loader, full compatibility, live CCP swapping or a bank assignment policy. Media availability, lookup latency and reentrancy need explicit assessment.

## Evidence

See docs/engineering/evidence/2026-12-27-cpx-shared-overlay/README.md, results.csv and the trial sources. All 24 emulator cases passed replay. The 63K package windows measured 21,504 bytes on cpmsim and 13,312 on stock RomWBW. Both 62K fallbacks allowed 25,600 bytes. Eight small packages or four mixed sizes were exercised. The fixed MMS sizes stayed at 512 and 506 bytes respectively. No package storage came from MMS.

Prefer the cached prototype for further study because it skips 121 logical reads on repeat hits for the three-package workload. This is an implementer recommendation only. Cache invalidation, package lifecycle and stable reconstruction metadata remain open. No production design is selected.
