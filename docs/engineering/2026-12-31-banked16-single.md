# Banked 1.6 Phase B — separate command policy from session state

31 December 2026 · Developer study · Unassessed

**Retire the working mirror. Keep a single live variable and alias table and give it one implementation boundary.** The dispatcher decides which command runs. It should have no reason to know how an alias is packed, where a record ends or how an insertion makes room. Bank placement is a private implementation choice within that boundary.

## What was wrong with the earlier design?

[PR #144](2026-12-31-banked16-owner.md) removed a validator but still copied the used records to every consumer. The first direct-access prototype removed those copies while leaving the linker free to pass every host symbol to the dispatcher. It was faster and still too easy for a caller to depend on storage details. A future change to record encoding could have spread into dispatch, prompts, history and persistence without a clear review boundary.

The second change was a source and dependency redesign. It produces identical bytes to the final runtime experiment. This separates the cost of the algorithm from the benefit of changing which modules may use it. All 20 images matched after extraction into explicit assembly sections.

## What owns what?

| Responsibility | Allowed knowledge | Boundary |
|---|---|---|
| [Dispatch](../../tools/audit16/single/environment/dispatch.inc) | Order of expansion, normalization, built-ins, monitor, CPXs and program launch | No record addresses, allocation math or commit entry |
| Expansion and classification | Current line, alias result, bounded output and success or cancellation | Publication occurs only after successful expansion. Unchanged lines stay in place |
| [Variable store](../../tools/audit16/single/environment/store.inc) | Key rules, ordering, visibility, edit bounds and suffix plan | The host holds the sole live table. The plan is private to one operation |
| [Host commit](../../tools/audit16/single/environment/splice.inc) | Checked source, destination, tail length and six bytes of edit parameters | Move in overlap-safe order, clear a shrunken tail, write the record and publish the count last |
| [Snapshots](../../tools/audit16/single/environment/snapshots.inc) | Two deliberate copies for explicit EPUSH and EPOP | No snapshot is a live lookup cache. Location push and pop use BDOS separately |
| [History](../../tools/audit16/single/environment/history.inc) | Its own descriptor, record buffer and five editor entry points | Read and write directly between the bound region and the history workspace |
| Transport | Local and remote addresses, length, direction and mapping protocol | No record semantics. Firmware calls occur at complete mappings |

The [linker](../../tools/audit16/single/environment/envlink.py) imports named symbols per section. It links declared assembly sources for these services instead of rewriting the old command parser in Python. The environment exposes command operations and shared lexical helpers separately. The editor has a history entry table. The monitor gets the lexical helpers without the variable service's private labels. The application and CPX interfaces are unchanged. No public service registry, general plug-in layer or new bank is needed.

**This is still a split implementation.** The store in Bank 2 computes the edit geometry and the host in Bank 0 applies it. They share a private parameter layout. Moving the splice into the host removes the previous multi-burst live assignment. Publishing a count last does not make an in-place operation crash-atomic. Restore still spans multiple transfers. Neither an arbitrary reset midway through a move nor arbitrary reentrant callers are qualified.

Prompt rendering uses the existing host routines. Import still checks incoming files independently before replacing live state. Names, PATH, directory navigation, file associations and shell context retain their existing owners. This experiment does not unify every command service. In particular the legacy host and file helper still understand the record format, the display and monitor still use source extraction, and the dispatcher retains the release reader and B2STAT routes for comparison.

## Architecture tests

On cpmsim and RomWBW the test linker rejected a deliberate private table reference in dispatch, history, location handling, argument parsing, expansion and classification. It also refused scratch placed over a saved frame and over executable code. Relocating the expansion buffer to the retired transfer window changed the Bank 2 image while preserving the entire 256-byte dispatcher partition. Reversing that move reproduced the original link. These are build checks for named dependencies and address collisions. They cannot prevent all possible absolute addresses in assembly.

A separate emulator observer filled 4EB0h–50FFh and 4C80h–4CFFh with address-dependent patterns and checked them at command returns. Both machines preserved the patterns through exact capacity, rejected growth, expansion overflow, shifts in both directions, mixed-case alias expansion, list, delete, empty value and stack restore. This checks persistent writes at the observation points. The second interval receives no capacity credit because the earlier ledger had classified it as an unassigned gap.

## Physical cost

All figures below are bytes relative to PR #144. Figures measure code in the linked spans. Each bank has its own budget.

| Change | cpmsim | RomWBW |
|---|---:|---:|
| Additional active Bank 0 code within existing reservations | 72 | 54 |
| Reduction in Bank 2 linked code | 354 | 350 |
| New contiguous spare space within the 1,536-byte variable partition, total | 626 | 592 |
| Separate retired contiguous transfer reservation | 592 | 592 |
| Memory returned to the global allocator | 0 | 0 |

All three host pieces total 108 bytes. Removing obsolete byte transfer gates offsets part of that cost. The variable partition starts at 4000h, the retired window at 4EB0h. Do not add headroom to code reductions or count separated regions as one. The 8 KiB segment and three core banks remain fixed. The link now reserves the 128-byte expansion buffer explicitly. The 197 diagnostic bytes in Bank 0 remain intact.

## Measured behavior

The controls are released 1.5 and the preceding isolated owner trial. The new composition includes neither the kernel study nor the separate reader retirement. Measurements are command dispatch T-states and bytes through the observed transfer routines. History activity outside the dispatch interval is excluded.

| MMS 63K command | Bytes, previous → current | cpmsim T-states | RomWBW T-states |
|---|---:|---:|---:|
| VAR A=One | 67 → 43 | 49,482 → 33,813 | 64,259 → 46,476 |
| ECHO %A% | 34 → 29 | 27,334 → 27,560 | 47,820 → 48,259 |
| 70-byte assignment | 420 → 177 | 116,496 → 66,336 | 149,397 → 84,069 |
| Dense replacement | 806 → 65 | 271,824 → 185,702 | 311,861 → 203,047 |
| Lookup at 243 bytes occupied | 280 → 49 | 155,695 → 133,769 | 206,826 → 178,859 |
| EPUSH | 196 → 109 | 64,786 → 50,260 | 80,757 → 65,346 |
| EPOP | 449 → 282 | 88,653 → 63,478 | 114,593 → 85,854 |

All 272 pairs matched command and first reply. Against PR #144, 247 were faster, eight unchanged and 17 slower. Sixteen slowdowns were short expansions, the other an undefined lookup. The largest penalty was 439 T-states. Mapping counts rose in 18 pairs. Against 1.5, 264 were faster and eight unchanged. Peak sampled dispatch stack use fell from 20 to 18 bytes and 28 to 24 respectively across the combined workloads.

Removing the transfer loop removed its periodic firmware calls. A preliminary dense RomWBW lookup gap rose from 79,180 to 105,291 T-states. The final build consolidates identifier, search and text retrieval into one host operation and explicitly polls after validation for occupied spans of at least 64 bytes. The gap returned to 79,180. Of 136 RomWBW pairs, 13 gaps improved and 123 were unchanged against PR #144. This is interrupt eligibility, not proof of sustained device delivery. The long file-helper gap around clear remains.

## Qualification and next design decision

The ordinary 63K, MMS 63K, MMS with TCAP 63K and 62K fallback configurations on both platforms returned from maximum COM execution. Linked host and primary and backup segments match across all 20 images. MMS remains 512 bytes on cpmsim and 506 on RomWBW in the measured MMS profiles. Storage, firmware and RSX reservations are unchanged.

Each platform passed 73,984 assembled splice cases compared with an independent reconstruction, including opaque suffixes, and 3,208 paired validator cases. The longest sampled splice took 8,536 T-states. Live injection preserved an intervening edit and rejected malformed state. The ordinary regression scenario exercises seven cumulative admissions, orderly eighth refusal, CPX state and history. Additional suites cover stacks, malformed import, session definitions, console, nested shells, associations and TCAP. These are developer results only.

**Next, put the responsibility for interpreting persisted records under the same contract as live operations.** First compare prompt, file import and interactive behavior on a shared corpus. They should agree on record validity while retaining different failure actions. Keep validation of untrusted input separate from resetting live state. Decide whether the private split planner is justified by the host budget before integrating. Avoid moving services solely to make a bank diagram look simpler.

[Reproduction and code](../../tools/audit16/single/README.md) · [Paired runs](evidence/ccp16-single/paired.csv) · [Address ledger](evidence/ccp16-single/layout.json) · [Raw evidence](evidence/ccp16-single/observations.zip) · [Decision candidate](decisions/pending/2026-12-31-banked16-single.md)
