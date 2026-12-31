# Banked 1.6 Phase B — one owner for the live variable table

31 December 2026 · Developer experiment · Integration and independent assessment outstanding

Carry the bounded transfers and common validator into integration. Keep the second validation at the point of mutation. The cost of transporting unused space dominates short assignments. The second validation protects real state that can change between expansion and dispatch.

## Scope and ownership

The control is the [Phase A verified Banked 1.5 build](2026-12-31-banked16-audit.md). This experiment changes the composer in a scratch directory. It isolates the change from the earlier reader removal and [kernel work](2026-12-31-banked16-kernel.md). Results cannot be added to those trials.

Bank 0 owns the bound variables and aliases. Prompt, expansion, VAR, ALIAS and the environment stack now use the same host V_READY entry at 360Bh. It checks the bound descriptor, record lengths, names, order and zero padding. Invalid live tables retain reset and stop behavior. The new padding loop accumulates nonzero bytes across partial and full pages. The host routine drops from 271 to 269 bytes with fixed entry points. Leave the two bytes uncredited.

Bank 2 keeps identification, lookup and edit code. Its duplicate full validator is gone. The file importer keeps a separate check so an invalid input file cannot reset a good session.

- Each consumer reads eight bytes of descriptor and the used prefix including its two-byte count. Dispatch already has the classified line. Fetch raw spelling for variable commands that need it.
- An edit writes the larger of old and new used lengths, clearing stale bytes on shrink. Queries and rejected edits do not write back the table. Pass the kind byte to host print and special operations. An import stays authoritative.
- EPUSH reconstructs the known zero tail locally. EPOP restores all 256 bytes.
- CN_NORMAL can call BDOS 182 between stages. ECP_FINAL can bypass expansion. A literal command can be an alias. A cached snapshot or a skipped validation would require stronger guarantees than these paths give.

## Paired measurements

Ordinary 63K, MMS 63K, TCAP with MMS 63K and 62K fallback on each emulator contributed 152 command pairs. Two additional MMS 63K runs contributed 120 pairs including mixed case, aliases, deletion, 40 small records, growth to 243 bytes, clear and stack restoration. All 272 matched on profile, command and first reply. Dispatch time, transfer bytes and mapping counts fell together in 264 pairs. Eight REM controls were unchanged. The pairs include repeated operations and are not independent workloads.

MMS 63K examples show release → trial. Transfers count bytes through the observed cross-bank routines on either machine. Dispatch time is in Z80 T-states, excluding typing.

| Command | Bytes | cpmsim | RomWBW |
|---|---:|---:|---:|
| VAR A=One | 1,407 → 67 | 196,691 → 49,482 | 266,530 → 64,259 |
| ECHO LATENCY | 310 → 36 | 69,601 → 33,963 | 114,000 → 64,400 |
| ECHO %A% | 302 → 34 | 62,526 → 27,334 | 96,974 → 47,820 |
| VAR with 70-byte value | 1,608 → 420 | 249,862 → 116,496 | 332,455 → 149,397 |
| EPUSH | 883 → 196 | 137,738 → 64,786 | 185,167 → 80,757 |
| EPOP | 1,136 → 449 | 161,707 → 88,653 | 219,105 → 114,593 |

Short assignment now reads 49 and writes 18 bytes. Mapping counts fell from 736 to 64 on cpmsim and 1,704 to 184 on RomWBW. At 243 bytes occupied, RomWBW ECHO %A39% improved only 4.2% (215,891 → 206,826). Near capacity most of the table still crosses banks.

The first short assignment prototype worsened the RomWBW interrupt eligibility gap from 34,372 to 35,065 T-states. The revised padding loop and prevalidation checkpoint reduced it to 21,959. Across 136 RomWBW pairs, 116 gaps shrank and 20 were unchanged. This measure cannot establish sustained device service. Long gaps remain, including about 1.69 million T-states around clear. Loader and CTC behavior require separate evidence.

Ordinary sampled dispatch stack peaks grew from 16 to 18 bytes on cpmsim and 26 to 28 on RomWBW within 96 bytes. Dense peaks fell from 22 to 20 and 30 to 28. Editor and host samples were unchanged. Sampling does not establish a worst case under interrupts.

## Linked capacity and checks

| Bank 2 start | cpmsim bytes saved | RomWBW bytes saved |
|---|---:|---:|
| 4000h variable handling | 212 | 218 |
| 4B40h checkpoint | 36 | 36 |
| 5100h transfer | 6 | 6 |
| 4D00h stack | 5 | 5 |
| 3200h loop | 8 | 8 |
| Total | 267 | 273 |

Within 4000h–45FFh the code shrank from 1,445 to 1,233 bytes and 1,463 to 1,245 respectively. Contiguous headroom there is now 303 and 291 bytes. All savings remain inside the fixed 8 KiB reservation. No Bank 0 allocation was released.

Reassembly checked all 20 trial images against the linked host and primary and backup segments. Existing memory, RSX and session layouts were retained, including three core banks, seven RSX slots and MMS footprints of 512 and 506 bytes. No firmware or storage changes. Maximum COM returned on all eight profiles.

Each platform passed 3,208 paired assembled validator cases under libz80 with BDOS output stubbed, including disabled state, synthetic capacities up to 580, final padding faults and 2,048 single-bit changes. Synthetic sizes do not expand supported editing capacity. Live emulator injections before the second validation preserved an intervening Old → Nld edit while adding B=Keep and rejected C=Rejected after padding corruption. An invalid count at first validation reset the table. Subsequent assignment and expansion succeeded.

Boundary, stacks and session suites passed on both MMS 63K systems and integration passed on both TCAP profiles. These checks include import, nested shells and prompt behavior. No fresh seven-admission exhaustion test or full CPX interruption sweep was performed. Before deployment, combine with the other Phase B changes and interrupt multi-burst commits at each boundary to verify recovery. No atomicity claim.

[Paired observations](evidence/ccp16-owner/paired.csv) · [Linked spans and image hashes](evidence/ccp16-owner/layout.json) · [Raw runs and logs](evidence/ccp16-owner/observations.zip) · [Reproduction](../../tools/audit16/owner/README.md) · [Decision candidate](decisions/pending/2026-12-31-banked16-owner.md)
