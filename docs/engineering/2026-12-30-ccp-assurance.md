# Banked 1.5 CCP programme — independent assurance handoff

**Baseline** [Banked 1.4.1](https://github.com/CPMArchives/BetterCPM-Banked/releases/tag/banked-v1.4.1), b9311a6366d6393922a3a9df5575f0f3ae0881c0

**Candidate** [PR 130](https://github.com/CPMArchives/BetterCPM-Banked/pull/130). Record the reviewed head SHA. Hold production merger and publication for the Coordinator. These are developer results. Independent assessment remains open.

## What to assess

Build the matched composition using the [engineering instructions](2026-12-30-ccp-integration.md#reproduction). Use isolated disks. Intermediate staging images contain calls into a host that has not yet been installed. The resulting media carry baseline identification. Do not use the release installer to mix versions. The opt-in path leaves the existing release build selectable.

Assess the CCP delta and integration boundaries. The driver and MMS programmes keep their existing release scope. Compare the [20 image hashes](evidence/2026-12-30-ccp-images.json), [developer matrix](evidence/2026-12-30-ccp-matrix.json) and [observer data](evidence/2026-12-30-ccp-observers.json). Confirm failure behavior independently, especially where a command could fall through to a transient of the same name.

| Area | Developer exercise and review focus |
| --- | --- |
| Layout | Check the eight Bank 0 extents against both linked hosts and the Bank 2 code and scratch boundaries. Verify B2STAT returns plus then minus across maximum COM. Only 197 of 1,967 bytes remain free across 49, 82 and 66 bytes. |
| Boot and TPA | On each platform use plain 63K, MMS 63K, 62K and MMS 63K with TCAP. Run maximum and oversized COMs. Boot the RomWBW paired selector automatically and manually. Validate alternate load on checksum and missing-file errors. The both-missing retry and five invalid history descriptors were injected on cpmsim. |
| CPX | Verify the startup marker before keyboard input separately from the real resident DIR. Replay the six Function 176 replies on both 63K MMS base images. Check four occupied entries, rejection of a fifth, carrier validation, reverse cleanup, schema reset, unload compaction and survival of neighboring records. |
| Recovery | Exchange in a full profile. Refuse a missing or duplicate candidate. Force initializer failure and a BDOS warm boot. Check the old stem, data, other commands, released capacity and operation after recovery. Keep both disk files available. |
| Environment | Change readers, verify alias protection, variable and alias expansion, named directories, PATH, PROMPT, history and session context. Refuse missing or corrupt readers without losing the active one. Repeat VAR save, merge, load and malformed import. Check two EPUSH levels and eight PUSH levels independently, including full and empty conditions. |
| Console | Exercise backward and forward history, editing and line submission, GET protection and boundary checks, PEEK, POKE, SAVE and a subsequent VER /V. Use the host CR/LF fix with the stock ROM. Compare unpaced input to the control. |
| Integration | Admit seven mixed RSXs while CPXs are active. Refuse an eighth and use the installed services afterward. Exercise nested MENU and FILES, pause, active unload refusal, wake, ECP, association handling, TCAP mode changes and the released driver port or IRQ fixture. |
| MMS | Verify 512 bytes on cpmsim and 506 on RomWBW. Exercise BLOCKS and LIMITS on each MMS profile and repeat BLOCKS after reader restoration. On disposable RomWBW media use the released storage relinquishment and activation procedure. |
| Timing | Compare the same two dispatch boundaries. Review the longer masked intervals separately from driver functionality. The measured RomWBW VAR interval grew from 43,553 to 462,000 T-states. No owner threshold was set. |

The RomWBW TICKS sequence in the matrix must read PASS, PASS, FAIL. The third invocation follows explicit CTC driver removal. The expected failure confirms that the previous service is no longer callable.

## Boundaries and residual risks

The replacement is a trusted 128-byte command reader sharing the host. Full offline image replacement is separate. State is cooperative and limited to 124 payload bytes per slot. Recovery cannot undo arbitrary callback I/O or overwriting a backing file. The environment stack saves variables and aliases. The location stack saves drive and user. Nested shells share session ownership.

Stack depths and interrupt eligibility are observed values on selected emulator workloads. No worst-case guarantee or NMI test is implied. The generic unpaced Backspace test lost input on both control and candidate. The corrected host source recipe was tested through a staged build. Reproduction from a clean pinned EmulatorKit checkout remains unverified. No physical hardware, release packaging, firmware modification or additional mandatory bank is involved.

## Decision disposition

[Central consolidation](https://github.com/CPMArchives/BetterCPM/pull/848) under EDR-0861 counted the [PR 129](https://github.com/CPMArchives/BetterCPM-Banked/pull/129) release scope once as [EDR-1155](https://github.com/CPMArchives/BetterCPM/blob/ccceda43c24bb798d4ba5e2a56cd16770e161181/docs/engineering/decisions/accepted/EDR-1155.md). EDR-1156 through EDR-1165 cover driver layout, reader replacement, state ownership, input, expansion cost, segment recovery, both session stacks, pending profile recovery, exchange and dispatch observation, respectively. The owner included both stacks. Depths, placement, reader format and recovery mechanics remain implementer choices. All eleven assessment fields remain Unassessed. Register admission does not authorize production merger or publication.

See the [operator guide](../user/CCP-15-TRIAL.md) and [programmer reference](../programmers/Banked-15-CCP.md). Report independent findings and any blocking defects to the Coordinator before a release decision.
