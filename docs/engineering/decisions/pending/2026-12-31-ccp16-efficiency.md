# Measure CCP data movement before choosing a Banked 1.6 layout

Subject: BetterCP/M Banked CCP and shared command state
Category: Architecture
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 31 December 2026, Banked 1.6 discussion and initial developer measurements. No production layout or release authorized.

## Context

EDR-1167 separates latency correction from longer-term architecture. The earlier placement study predates the released 1.5 correction. PR #140 implements reader retirement under a maintenance label. The owner suggested treating that work as the first step toward 1.6 and raised a wider efficiency review.

## Decision

Propose retaining released 1.5 as the control and using the isolated reader removal as the first 1.6 comparison. Preserve the original evidence. Leave a release retarget and the choice of layout open. Measure traffic, total execution time and interrupt gaps separately. Identify the authoritative copy, writers and lifetime of each shared region before removing copies or consolidating code.

## Alternatives

Moving all code to another bank leaves the cost of copying shared state unresolved and could exclude smaller systems. A general replacement interface would introduce new obligations while live reader selection is proposed for retirement. Merging repeated sequences solely because their bytes match risks breaking the switch gates that execute at corresponding addresses in two banks.

## Reason

On the PR #140 cpmsim 63K base driver image, VAR A=One moved 885 bytes into Bank 2 and 522 back through the measured helpers. Expansion reads 268 bytes of variable data and descriptor, classification reads the line again, the command imports 268 bytes of variable data and descriptor again and exports 256 bytes of table. Even literal ECHO reads the table. Repeated work is established. Safe elimination requires checking mutation, validation and recovery paths.

## Consequences

First test a literal-line shortcut and a single validated variable import independently. Preserve raw spelling, expansion and error handling, CPX lifecycle and rollback, nested shells, both stacks, drivers and storage ownership. Check the 63K and 62K profiles on cpmsim and RomWBW, MMS within 512 bytes, seven RSX admissions and no additional mandatory bank. Report contiguous space by bank separately from total gaps, including alignment, scratch, stack depth and legitimate overlays. The 764 bytes recovered in PR #140 occupy two ranges. This study claims no further savings.

## Evidence

Control banked-v1.5 at 6398a999e5fade09dd5a44f167126935dc84f333. Comparison [PR #140](https://github.com/CPMArchives/BetterCPM-Banked/pull/140) at 08b9549fcfb4a7b70a110d9e38ec5c2c7722ec76. See tools/ccp15/integrate.py, transfer.py, cycles.h and cycles.py at that revision. In docs/engineering/evidence/2026-12-31-ccp151/old.gap and new.gap, RomWBW short VAR took 266530 T-states and 1704 bank changes in both builds. The corresponding 1.4.1 control in docs/engineering/evidence/2026-12-30-ccp15-correction/control.gap took 43553 T-states and zero changes. Different functionality limits attribution. The corrected interrupt gap improved despite higher total work.

To reproduce the additional cpmsim probe, use observe.py's cycles build with the cpmsim runtime from the Banked 1.4 kit. In bc_before reset four unsigned counters when started is set. After the early return for inactive samples, while selbnk equals 2, count calls and sum 256*B+C separately at PC 5108h (GET0START) and 5145h (PUT0START). Print counters at the existing sample end. Recheck addresses against the transfer assembly symbols for any other build. The rebuilt host slot matched the sampled base/cpmsim-63/drivers.img. No guest instrumentation was added.

cycles.sample ran rem test, echo latency, var a=One and echo %A% in order, four times each. Triples below give bytes read from Bank 0 / bytes written back / observed bank changes. All four repetitions agreed. REM 0/0/2, literal ECHO 297/13/164, VAR 885/522/736, expanded ECHO 293/9/160. Read/write call counts were 0/0, 4/1, 10/4 and 4/1. Counts cover helper traffic in the dispatch window only. RomWBW byte counts, system-wide duplicate code, first-use costs and savings from proposed changes remain unmeasured.

## Phase A update

On 31 December 2026 the owner authorized the wider architectural and memory audit on cpmsim and RomWBW, including simplicity and maintainability, with findings due before redesign. The audit scope is accepted. The architecture and release proposals above remain proposed. This supplements EDR-1167. No deployment, redesign or reassignment of old ranges follows from this study.

Use the released, corrected images as the control. Compare address ownership, lifetimes, instruction cost and CPU interrupt eligibility separately. Do not infer slack from zero bytes, turn replicated gates into a savings claim or treat eligibility as a device-service measurement. A single total for all banks would obscure physical aliases and fixed local limits. The first-use CPX path and COM integrity checks require separate attention from variable dispatch. See the [Phase A report](../../2026-12-31-banked16-audit.md), linked maps, raw emulator observations and validation script. Reconsider the proposals only after review. The candidate is unnumbered and awaits central consolidation.
