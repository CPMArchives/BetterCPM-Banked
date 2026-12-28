# Independent feasibility follow-up for the Bank 2 CCP

29 December 2026 · BetterCP/M Banked · experimental only

Integration stays with the CCP integration thread. Please independently determine whether a small, directly backed CPX state area can remain available with all seven optional RSX positions occupied. Treat the split prototype as an input. Do not change its command loop, merge a study branch or prepare release media.

## Question

Can an unmodified legacy CPX chain coexist with an opt-in state service that uses the reclaimed Bank 0 window without consuming an RSX admission? Compare that design with the optional CVAL provider from [PR 117](https://github.com/CPMArchives/BetterCPM-Banked/pull/117). CVAL demonstrated a 127-byte transfer while occupying a compact position. The trial allocation at 3990h through 3ACFh is 320 bytes, including any future metadata. Two 127-byte payloads would leave 66 bytes before access code, identity, ownership and recovery costs. Treat that as an arithmetic upper bound.

## Independent work

1. Audit actual linked addresses, physical pages and overlapping lifetimes from cold load through bind, warm restart, Ctrl-C, MONITOR, nested shell return and offline recovery. Identify any path that reloads the whole BCP1 slot, including the test window. Check the paired mapping instructions, stack limits and interrupt assumptions independently.
2. In a separate experimental fixture replace the rotating pattern with distinguishable mutable state. Preserve reconstruction. Compare a direct resident service with the optional provider. Measure net payload after charging all code, tables and guards, including bytes outside the window. Count every occupied or retired RSX position.
3. Test independent CPXs, repeated warm exits and maximum COMs, failure during replacement, unload/reload, changed module with the same name, shell reuse and missing or invalid state. Reject stale ownership. Demonstrate a negative control that detects lost or wrongly inherited state. Report any unsupported lifecycle explicitly.
4. Use cpmsim and stock RomWBW for plain 63K, active MMS 63K and 62K fallback. Keep the three-bank core, no borrowed disk pages, at most 512 resident MMS bytes, legacy binaries, full RCP and existing CPX bounds. Require seven compact, extended and mixed optional admissions plus rollback. Measure command latency against the baseline.

Return a per-profile address and lifetime ledger, reproducible inputs, pinned hashes, positive and negative transcripts, and a recommendation. Separate simultaneous demonstrations from results obtained in different boots. A finding that there is no safe net payload is useful. Follow AGENTS.md and EDR-0861 and submit unnumbered candidates for central consolidation. Production remains unchanged.
