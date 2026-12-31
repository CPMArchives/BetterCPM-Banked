# Engineering Assurance → CCP Architecture 1.6 | Feasibility brief

Open a dedicated Banked 1.6 CCP architecture discussion in parallel with Dynamic CCP's 1.5 correction. The owner has approved the investigation. Physical placement and the eventual release design remain open. The Coordinator owns sequencing and cross-programme decisions. Engineering Assurance independently qualifies candidates when ready.

## First question

Can the CCP, its working data and CPX management reside together while preserving the existing application and extension contracts? Identify which services actually require a Bank 0 entry point, which data must survive replacement or warm boot, and which consumers need direct access. Produce an ownership and lifetime table before choosing a layout.

Compare the corrected 1.5 split as control, shared Bank 2 placement and dedicated CCP/CPX memory. Revisit [dedicated placement](https://github.com/CPMArchives/BetterCPM-Banked/pull/116), [shared placement](https://github.com/CPMArchives/BetterCPM-Banked/pull/118), [split dispatch](https://github.com/CPMArchives/BetterCPM-Banked/pull/119) and [recovered space](https://github.com/CPMArchives/BetterCPM-Banked/pull/122). A probe that borrows RAM disk pages does not establish deployable capacity.

## Deliverables

Provide a comparative memory map, net usable and largest contiguous space, minimum hardware, bank crossings, worst observed masked intervals, recovery behavior and compatibility risks on cpmsim and RomWBW. Account for 63K and 62K, seven RSXs, MMS, storage, nested shells, ECP, associations, TCAP, replacement, FCP and future task switching. Identify any proposed relaxation explicitly for owner review.

Send interface constraints that affect 1.5 to Dynamic CCP and the Coordinator promptly. Keep prototypes off the 1.5 branch. Return options, evidence, trade-offs and a recommendation to the Coordinator. Follow AGENTS.md and EDR-0861. No production merger or publication is authorized.
