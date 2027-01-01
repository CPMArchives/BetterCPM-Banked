# BetterCP/M Banked engineering handoff
## Can the CCP and its CPXs live in one dedicated 32 KiB bank?

28 December 2026 · cpmsim and RomWBW · feasibility investigation

**Assignment for the receiving thread.** Establish whether a dedicated command bank can keep the CCP and loaded CPXs resident across full-size transient programs, provide useful growth space and release usable Bank 0 memory. Build and test an isolated prototype on both emulators. Compare it with the existing reconstruction path. Return a recommendation with measured costs and explicit limits. The owner has authorized investigation only. Keep production, release media and the minimum hardware specification unchanged.

### Constraints and baseline

- Keep resident MMS at or below **512 bytes**. Current enabled builds use 512 on cpmsim and 506 plus six padding bytes on RomWBW. Account separately for every gateway, common byte and banked helper.
- Retain **63K TPA** (64,512 bytes, 0100h–FCFFh) and **62K fallback** (63,488 bytes, 0100h–F8FFh) on both platforms. Test plain and MMS-enabled operation. A 62K boot and a machine lacking a spare bank are separate conditions.
- Start from [Banked main at f4a66c59](https://github.com/CPMArchives/BetterCPM-Banked/tree/f4a66c59be1e3c811e97d641c0565509961434fb). Check current main, record any intervening changes and pin the actual comparison commits. Use the integrated CPX runtime and the 1.3.1 monitor correction. Preserve Standard carrier compatibility and existing commands.
- Read the latest AGENTS.md and decision guide, family register and both pending queues. Record material decisions as they occur under EDR-0861. Submit candidates for central consolidation without permanent IDs. The [study decision](decisions/pending/2026-12-28-dedicated-ccp-bank-study.md) reopens placement. The [existing runtime decision](decisions/pending/2026-12-28-banked-cpx-runtime.md) remains the production baseline.
- Proceed autonomously through measurement, prototype and verification on disposable media. Continue independent work if one route fails. Refer consequential architecture and product-policy choices to the owner. Do not merge or release.

### First question — what if there is no fourth bank?

A small machine can have only two switchable banks. With a 32 KiB common area and a 32 KiB window, 96 KiB provides two private banks, 128 KiB provides three and 160 KiB provides four. These are arithmetic examples. The two-bank case falls below the current three-owner layout. Even 160 KiB does not establish that firmware will expose four usable banks.

| Reference layout | Existing core | With one extra switching unit |
|---|---|---|
| 8000h split | 3 × 32 KiB private + 32 KiB common = 128 KiB | 160 KiB |
| cpmsim 9000h split | 3 × 36 KiB private + 28 KiB common = 136 KiB | 172 KiB if charged a whole bank |
| Stock RCZ80_std RomWBW | 16 physical 32 KiB banks, only three reported as application banks | No unclaimed fourth application bank established |

The three existing roles are system, transient application and resident services. On RomWBW reconstruct the actual 63K mapping at 16 KiB page granularity. The 62K diagram alone cannot establish what the 63K configuration can release. The [MMS guide](../user/MMS.md) describes cpmsim accounting. The [firmware investigation](../../src/banked/mms/README.md) explains why removing a drive assignment alone does not release its storage.

**Run the three-bank test first.** Prove the baseline still works with no extra bank. Investigate whether existing owners can safely share or vacate a bank, with a byte-level before/after map. If a fourth bank is genuinely necessary, demonstrate the existing reconstruction path when it is absent, including a 63K boot on a configuration that supported it before. Quantify any loss of state behavior. Then demonstrate the dedicated path with additional memory. Report stock, expanded and explicitly reclaimed configurations separately. Treat two-bank support as a separate question outside this study.

### Why reopen placement?

The default CCP occupies Bank 0 at 1E00h–3FFFh. The gateway begins at 4000h. The linked payload uses 8,694 bytes, the CRC two and padding eight. The CCP window also stages system components during cold installation. Its full size is the **maximum gross recovery** before relocation costs. RCP currently uses a separate temporary allocation, so moving it does not release another 8 KiB in Bank 0.

| Initial sizing calculation | Bytes |
|---|---:|
| Proposed command bank | 32,768 |
| Existing CCP allocation | −8,704 |
| RCP.CPX allocation, 7,993 bytes linked | −8,192 |
| Arithmetic remainder | **15,872** |

Measure what survives after allowing for vectors, alignment, dispatch, stacks, state, workspace, relocation, additional packages and recovery. Count existing allocations once. The 9,601-byte RCP carrier includes relocation information. Use its runtime allocation for residency. Verify that the loader can actually place executable packages in the private window.

A preliminary address review found the following scattered candidate gaps in the system core. The review excluded known workspaces, overlapping owners, runtime MMS hooks and recovery areas, and charged the full CCP slot. It did not establish that any gap is safe at every phase.

| Existing profile | cpmsim total / largest gap | RomWBW total / largest gap |
|---|---:|---:|
| 63K plain | 879 / 512 B | 930 / 512 B |
| 63K with MMS | 154 / 14 B | 206 / 28 B |
| 62K fallback | 916 / 512 B | 913 / 512 B |

The intersection across profiles was 151 scattered bytes, with a largest run of 14. Treat these as working estimates. Regenerate maps from the linked images and trace actual use. In particular, XSUB moves into the apparent 512-byte gap when MMS occupies its former location. Separate cold staging, warm return, steady use and recovery. Never infer ownership from a run of zeroes.

### Investigate in this order

1. **Find an actual bank.** Inventory physical RAM, the private/common split, current owners and lifetimes on each profile. Check cpmsim’s 9000h split where applicable and RomWBW’s 8000h split. Prove that a usable 32 KiB region exists. Price the actual physical switching unit. Distinguish a spare bank from a loader bank still serving storage, the resident-services bank, or RAM owned by HBIOS. Measure costs to MMS free space, RAM disk, future tasks and nested shells. Test stock RomWBW first. Never silently reclaim MD0 or require a ROM modification.
2. **Compare alternatives.** Keep shared Bank 0 with reconstruction as the control. Compare separate backing for declared mutable values, a required dedicated command bank, and an optional bank with shared-layout fallback. Report minimum RAM and banks for each. Explain feature differences when the extra bank is absent. Avoid promising identical state semantics without evidence.
3. **Prove entry and return first.** Run a minimal command processor in the selected bank, launch a maximal COM and return repeatedly. Trace bank selection, PC, SP, interrupt state, page zero, DMA, FCB and stack ownership at every transition. Show how the command bank calls the OS when Bank 0 is unmapped. Exercise BDOS, BIOS, console, file I/O, RSX and warm boot. A direct private CPX lookup of TICK through Function 182 previously failed on all six profiles. Test that route explicitly and distinguish it from a successful transient client.
4. **Move the real CCP and CPXs.** Load the default CCP, RCP and multiple additional packages. Verify relocation and execution in the new window, with symbols and guard bytes. Preserve the replacement CCP interface, Mini, cold start, shell overlays, ECP, file associations, TCAP, history, variables, aliases and command search. Run a size sweep to determine the largest additional package and the largest useful state block.
5. **Test state ownership.** Use independent counters, a multi-record mutable buffer and internal pointer checks. Distinguish true residency from reloading by tracking initialization counts and carrier reads. Compare normal commands, maximum transients, warm boots and monitor retirement. Exercise duplicate load, failed load, failed initialization, middle and last removal, explicit reload, incompatible same-name replacement, cold boot and interrupted changes. Test three- and four-level nested shells, parent restoration and destruction. Document whether state is per package, shell or session. Treat survival across reconstruction and reset on genuine removal as proposed acceptance behavior pending owner policy.
6. **Prove the net saving.** Produce before/after address maps with mutually exclusive lifetimes identified. Demonstrate use of reclaimed Bank 0 space with a checked test allocation through cold boot, warm boot and recovery. Subtract new stubs and permanent workspaces. Report the largest contiguous safe allocation in each bank, remaining common RAM, switching overhead and command latency.

### Required qualification

Run the following matrix for the control and each viable prototype. Use disposable disk copies and record ROM, simulator, source and image identities. Mark unavailable configurations explicitly. If the dedicated route requires more RAM, run both stock and expanded configurations and report the difference.

| Platform | 63K plain | 63K MMS active | 62K fallback |
|---|---|---|---|
| cpmsim | 64,512-byte COM | 64,512-byte COM | 63,488-byte COM |
| RomWBW | 64,512-byte COM | 64,512-byte COM | 63,488-byte COM, manual boot option 6 |

For every cell verify the final byte and return path before and after CPX load/unload. Reject an oversized COM without damage. Exercise RET, JP 0, BDOS 0, BIOS warm boot, Ctrl-C, SUBMIT/XSUB, repeated commands and recovery. Confirm actual MMS activation in the enabled cells. Repeat the [monitor DMA regression](2026-12-28-banked-monitor-dma.md) with guard checks and the [offline CCP replacement suite](2026-12-28-current-ccp.md). Test absent or exhausted bank supply, stale or corrupt packages, and a failed return. Require a safe documented result without damaging existing state or media.

### Evidence and decision requested

Return a side-by-side table of minimum memory, TPA, resident MMS bytes, net Bank 0 gain, command-bank capacity, largest additional CPX, mutable-state lifetime, compatibility and timing. Attach reproducible scripts, maps, checksums, guest transcripts, failure cases and candidate decisions. Label measured results, estimates, untested behavior and hardware gaps separately.

Recommend **adopt**, **offer optionally**, **defer** or **reject**, with reasons for each platform. State whether either target needs a higher minimum RAM configuration, what a low-memory user would lose and whether the benefits justify the cost. A prototype that boots only with extra memory establishes conditional feasibility. It does not settle the default configuration.

### Starting evidence

- [Integrated CPX runtime](2026-12-28-banked-cpx-runtime.md) and [guest harness](../../tools/check_banked_cpx.py).
- [Mutable state study, PR #112](https://github.com/CPMArchives/BetterCPM-Banked/pull/112) and [profile lifetime experiment, PR #115](https://github.com/CPMArchives/BetterCPM-Banked/pull/115). These are experimental controls. The latter preserved one byte per entry across all eight Standard and Banked configurations.
- [Historical Bank 0 audit](2.0-BANK-0-AUDIT.md), [command builder](../../tools/build_banked_commands.py), [integrated media builder](../../tools/build_banked_13.py), [CPX binding](../../tools/banked_cpx.py) and [MMS placement](../../tools/banked_mms.py). Recheck historical addresses against the pinned build.
