# Banked 1.6 Phase C — What belongs in the kernel?

**Give the running application a dependable service path even when the shell is unavailable.** Keep the command processor responsible for interpreting commands. Give the session a single owner for each definition and each pending return. The first practical test is whether an application can use line input during an associated launch and still return to the right drive and user.

This is a design recommendation under [the 1.6 programme](https://github.com/CPMArchives/BetterCPM-Banked/pull/146). All observations concern [released 1.5](https://github.com/CPMArchives/BetterCPM-Banked/tree/6398a999e5fade09dd5a44f167126935dc84f333). The [loader](2026-12-31-banked16-load.md), [kernel](2026-12-31-banked16-kernel.md) and [single-store](2026-12-31-banked16-single.md) experiments remain separate. No product change or recovered byte is claimed here.

## The most important unresolved ownership question

[CPX staging](../../tools/banked_cpx.py) moves the public Function 10 buffer from 4EFFh to 1CFFh on the assumption that the shell and association overlays have returned. The buffer can occupy 257 bytes through 1DFFh. The [association module](../../src/banked/assoc.mac) runs at 1C00h–1DFFh. In all eight driver images the actual line routine stores the requested length at 1CFFh and passes that address to the line service. The overlap begins even with a small request.

The distinction that matters is between returning from the entry routine and completing the association. The launch path calls 4900h. The [stub](../../src/banked/astub.mac) can subsequently forward file work via 4906h to 1C06h, whose jump targets 1D51h. Warm processing calls 4903h, which can call 1C03h while restoration is pending. The image checks confirm all three callers and the overlay vectors. A shared address is established. A failed application has **not** been demonstrated. The ordinary test below ran outside an active association.

Test each B, C and S association with a short and maximum legal BDOS line, then file activity, ordinary return and warm abort. Observe the active flag, bytes still required, any reload, queue publication, drive, user and next prompt. Compare with a direct invocation. If the two lifetimes coexist, give the pending return durable storage and isolate input scratch. If they cannot coexist, encode the condition in a regression test and the layout checks. Resolve this before claiming any overlay as free.

## What applications actually called

A disposable COM exercised version, print, buffered input, DMA selection, open, sequential read, close, direct BIOS console status, drive and user queries. It read its own first record and returned to the prompt on eight profiles. The [80 recorded intervals](evidence/ccp16-kernel-boundary/calls.csv) show the following.

| Observed private instruction addresses | Intervals |
|---|---:|
| Bank 0 1000h, 1350h and 4000h, each | 80 |
| Bank 0 6000h | 72 |
| Bank 0 4260h, direct BIOS status | 8 |
| Bank 0 4C0Ch, print | 8 |
| Bank 0 4C18h, line | 8 |
| Bank 0 CCP 1E00h–3FFFh | 0 |
| Bank 2 below 8000h, including CCP 3200h–51FFh | 0 |

These calls support an application path independent of CCP execution. They do not prove independence from CCP data, high memory, drivers, interrupts, extension calls or recovery. In particular [console.mac](../../src/banked/console.mac) combines both public console entries with startup, warm processing and integrity work. Moving it intact would tie the application's console to the shell. Splitting responsibilities can initially leave every entry address alone.

## Proposed architecture

Use ordinary named assembly entries within a bank. Where a mapping must change, one gateway saves the caller context, checks bounds, transfers the required bytes and restores the caller on every exit. Avoid a universal message protocol. A module may own persistent data while its code is reconstructed. A command can require privileged work without owning the mechanism.

| Authority | Operations and state it owns | What can disappear or move |
|---|---|---|
| Platform and gateway | Page zero, map selection, entry and callback stacks, interrupt state, bounded transfers, firmware adaptation | Scattered map changes and knowledge of a specific machine in command routines |
| Application kernel | BDOS semantics, direct BIOS contract, FCB and DMA handling, console I/O, current drive and user | Shell startup, error prose and command parsing from public service paths. Preserve distinct direct BIOS register semantics |
| Storage and recovery | Active drive map, media validation, cold discovery, recovery route, publication of a verified map | Cold staging after successful handoff. Recovery must work if the shell or proposed map fails |
| Execution | Validated destination, size, load integrity, launch, minimum warm return and restoration of borrowed resources | Search order and association choice. Share the integrity primitive only where parameters and call safety agree |
| Resident services | RSX identity, live dispatch, device routing, safe removal, pending input, MMS leases and NDR operations | Separate installation and verification work from invocation. Reuse installation scratch only after rollback and interruption tests |
| Session | Definitions, protection, PATH, PROMPT, history, environment and location stacks, pending nested commands, association and ECP continuations | Second live variable table and independent mutation rules. Query drive and user from the kernel. Keep explicit saved snapshots for POP and rollback |
| CCP | Read and edit a line, expand, resolve, dispatch, render errors and prompts, decide search and fallback order | Replacement reader and diagnostic B2STAT route are retirement candidates. Check published uses and recovery dependencies first |
| CPX manager and packages | Validated package chain, durable mutable state, reconstruction, initialization, cleanup and rollback. RCP and other extensions own their commands | Disposable executable copies after use. Keep the last good state until replacement succeeds. Never spend an RSX admission for CPX state |
| Build system | Resolve named imports, check spans by lifetime and reject private references across boundaries | Source substitutions that silently reassign workspace. Replace incrementally with explicit declarations and image comparisons |

A normal launch should follow one sequence. The shell resolves a command. The session records what must resume before execution borrows anything. The loader either fails without publishing a runnable image or transfers control. A warm entry first restores a safe map and stack. It completes or unwinds the pending operation exactly once before the CCP reads another line. A second warm entry during restoration must find enough state to retry safely. The shell must never be the only place that knows how to recover the machine.

Keep the existing physical split initially. Whole-CCP relocation would still leave the public console, callback and recovery obligations. A fourth bank would hide the ownership problem and change the hardware requirement. A general message kernel would add transfers on working direct paths. The simplest useful change is to restrict what each existing routine may assume about another routine's data.

## Inventory and physical limits

The [source review](../../tools/audit16/kernel/owners.txt) assigns each manifest name a caller class, dependencies, lifetime, placement and proposed disposition. The [evidence archive](evidence/ccp16-kernel-boundary/evidence.zip) expands that review into 869 placements for 111 distinct names, 577 finer region records, 718 directory entries across the driver disks and the two raw trace files. All 20 image hashes and eight component and memory maps matched [Phase A](2026-12-31-banked16-audit.md). Coverage is complete at manifest granularity. The directory listing does not classify every transient's internals. Neither the static review nor the probe is a complete call graph.

| Profile | Bank 2 CCP link writes | Unassigned sum | Largest gap | Resident MMS |
|---|---:|---:|---:|---:|
| cpmsim 62K | 4,694 | 7,835 | 3,072 | — |
| cpmsim 63K plain | 4,694 | 11,931 | 7,168 | — |
| cpmsim 63K MMS | 4,694 | 11,931 | 7,168 | 512 |
| cpmsim 63K MMS and TCAP | 4,694 | 11,932 | 7,168 | 512 |
| RomWBW 62K | 4,832 | 7,835 | 3,072 | — |
| RomWBW 63K plain | 4,832 | 4,763 | 3,072 | — |
| RomWBW 63K MMS | 4,832 | 4,763 | 3,072 | 506 |
| RomWBW 63K MMS and TCAP | 4,832 | 2,972 | 1,024 | 506 |

All sizes are bytes. Link writes include data and patches. The unassigned spans are address arithmetic, without permission to allocate them. The tightest profile cannot accept a contiguous 2 KiB addition under this map even though the sum exceeds 2 KiB. Check physical placement after deciding which data must coexist.

* In inventory.csv, offsets and capacities describe image construction. The 8,704-byte CCP package, its linked regions, the 588-byte session area at 70B4h and workspaces are different views. Do not sum them. Cold staging, later overlays and run addresses need separate lifetimes. regions.csv uses exclusive ends.
* The 762-byte console in a 767-byte slot illustrates the cost of mixed responsibilities. Five spare bytes cannot fund another general interface there. Keep existing vectors while separating source ownership.
* [Profile checks](evidence/ccp16-kernel-boundary/profiles.csv) preserve the 63 KiB and 62 KiB address budgets, seven configured RSX slots and the 512-byte MMS limit. Those are structural checks. This study did not repeat maximum COM, seven admissions, device-backed timing or storage recovery qualification.
* Preserve the existing hardware, disk ownership, firmware and compatibility constraints. Keep private F3h discovery until its consumers have been inventoried. Keep nested shells independent of the decision on replacement command readers.

## Recommended order

1. Resolve the association lifetime question on both platforms. If an actual release failure reproduces, report it separately and isolate the repair from 1.6 work.
2. Separate public console entry, warm recovery and loader integrity in source with stable addresses. Compare the same guest, device-backed service, maximum and oversized loads and interrupted returns. Count bank transitions, worst interrupt gaps, stack depth and bytes by owner.
3. Give prompt, VAR, aliases and file import one record contract. Compare valid, malformed and protected cases before deleting a validator. Keep failed import distinct from damage to live state. Use the single-store experiment as a candidate.
4. Review RSX admission versus invocation, driver recovery, storage and MMS one service at a time. Keep working boundaries intact. Require a concrete dependency removed or a failure made easier to contain before changing them.

[Reproduction](../../tools/audit16/kernel/README.md) · [Decision candidate](decisions/pending/2026-12-31-banked16-kernel-boundary.md)

This is a study for review. No production merge or publication is authorized.
