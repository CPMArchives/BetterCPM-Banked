# Share command scratch space between shells and association launches

Subject: BetterCP/M Banked command environment
Category: Memory placement and configuration
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. The owner requested CONFIG management and coexistence with nested shells. The study author chose the overlay and registry experiments.
Related: EDR-0284, EDR-0861, EDR-0961, EDR-0969

## Context

The earlier queue adapter and the three-level shell loader both used command scratch space. Neither can depend on the TPA surviving a transient launch. Keep the 512-byte MMS ceiling and both memory profiles.

## Decision

Test two CRC-checked images at 1C00h through 1DFFh. Capture the loader identity before fetching the association code. Finish restoration before the shell consumes another command. Resolve the pending command entry from the assembled CCP symbols. Test CONFIG switches and one A0 registry record with temporary and backup names. Use two reserved script slots and seven document slots with explicit handler policies. Keep the resolver opt-in. Select the updated shell manager that recognizes SHLL by identity. Keep three distinct states for inactive, handler execution and queue finalization. Only handler execution redirects the private FCB. Release ownership after the finalizer returns. Keep the private reply metadata outside the replacement text.

## Alternatives

Keeping both routines live overlaps code. Reserving transient memory reduces the maximum program size. Adding another RSX consumes a slot. A menu remains a possible interface after the data and launch contract stabilizes.

## Reason

Shell capture and handler restoration have disjoint lifetimes in a sequential launch. A saved record permits the transient resolver to read changes without a new permanent table.

## Consequences

The first implementation cleared ownership before attempting the rename. A BIOS write abort during publication then stranded the closed stage and blocked the next submission on both cpmsim profiles. A separate finalization state preserves cleanup on a second warm entry without redirecting its rename. The stub now uses 103 of 109 bytes. The trial adds disk reads, a shorter private replacement limit and a dependency on readable boot media. Revisit before introducing overlapping activity. A literal pending entry caused an invalid PDS on cpmsim. Symbol binding fixed the control run. A dotted name skipped the normal COM lookup and inherited an old user number on the first launch after a directory change. Save the restored user before selecting the resolver. That uses the last ten bytes of the private dispatch slot.

## Evidence

The local tests/assoc13 study starts from Banked 4dec2c0acb425d8dfdd559eef104b952f82d4667 and the association integration study at 1278725e. Clean rebuilds matched all eight control and test boot images and the SHLL package. After a simulated BIOS write failure during final publication, both 63K and 62K profiles on cpmsim and emulated RomWBW suppressed the aborted child, preserved A4, accepted a new submission and left no queue residue. All four profiles executed a full-TPA handler at depth three, restored all saved frame bytes, and processed a B7 script through original DRI SUBMIT in A4 before resuming the third shell. The 63K profiles retained identical 512-byte MMS slots with 512 code bytes on cpmsim and 506 plus six pad bytes on RomWBW. The 62K controls use the fallback without MMS. The cpmsim runs also covered the other two write phases and Retry, deliberate registry and overlay corruption and three interactive menus. These are author observations on disposable media. The private 123-byte rewrite format, fixed A0 handler location, small registry and overlay lifetime require review before integration. Independent assessment pending.
