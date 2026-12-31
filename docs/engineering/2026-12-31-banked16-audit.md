# BetterCP/M Banked 1.6 architectural and memory audit

31 December 2026 · Phase A · Developer study · No production change

**Recommendation. Keep the current three logical banks as the reference. Investigate integrity-check cost first, then command-state traffic and placement.** The two largest inefficiencies occur on different paths. A faster command dispatcher would barely touch the longest measured pause. A fourth bank would leave the repeated checks and copies in place.

This audit uses released Banked 1.5 (6398a999e5fade09dd5a44f167126935dc84f333) and the unchanged implementation on 88992ba8. [PR #140](https://github.com/CPMArchives/BetterCPM-Banked/pull/140) is an isolated reader-removal comparison. Its label and release target are unchanged. The pre-correction placement study in [PR #133](https://github.com/CPMArchives/BetterCPM-Banked/pull/133) supplies historical context. Its hypothetical budgets do not describe these binaries. No 1.6 layout has been chosen.

## What was verified

- Eight profiles, each with a 19-command sequence. Two additional focused RomWBW replays bring the count to 190 command observations. The tests exercised variables, literal and expanded output, first and repeated RCP use, maximum COM execution, both stacks and the B2STAT diagnostic. All completed the checked sequence. These are observations from developer fixtures, not 190 independent qualification cases.
- Rebuilt all 20 single-profile engineering images. Every SHA-256 matched the [1.5 correction manifest](evidence/2026-12-30-ccp15-correction/images.json). Reassembled the Bank 0 host and compared it and both Bank 2 file copies on each image. The archived and freshly rebuilt profile sets gave identical initial ledgers. This checks engineering images, not all distribution packages or upgrades.
- The 63K profiles use FD00h as the upper boundary and the 62K profiles use F900h. BIG verified the maximum extent in every profile. The fixed MMS module matched the actual images, with 512 code bytes on cpmsim and 506 plus six pad bytes on RomWBW. Plain and fallback builds omit the module. Each map retains seven service slots. This audit made no changes to storage, drivers, firmware, MMU policy, TPA, CPX compatibility or admissions. It did not repeat exhaustion, failure injection or peripheral assurance.

[Measurements](evidence/ccp16-audit/measurements.csv) · [Linked maps and duplicate candidates](evidence/ccp16-audit/maps.json) · [cpmsim](evidence/ccp16-audit/cpmsim.jsonl) · [RomWBW](evidence/ccp16-audit/romwbw.jsonl) · [Focused traces](evidence/ccp16-audit/focus.jsonl)

## 1. The largest measured delay is in integrity checking

The RomWBW observer recorded the longest interval between opportunities to accept a maskable interrupt that overlapped dispatch. A second pass charged elapsed T-states to the preceding instruction. The reader contains the same 28 bytes as the assembled CRC16 loop at Bank 0 addresses 1199h through 11B4h. Attribution below requires the system mapping as well as the PC.

| Focused run | Longest interval, T | In that CRC loop, T | Share | Interval at 4 MHz |
|---|---:|---:|---:|---:|
| 63K MMS, BIG | 42,510,092 | 35,229,991 | 82.9% | 10.63 s |
| 62K, BIG | 38,312,052 | 34,672,193 | 90.5% | 9.58 s |
| 63K MMS, first DIR /VER | 1,127,156 | 1,117,039 | 99.1% | 282 ms |
| 62K, first DIR /VER | 1,127,129 | 1,117,039 | 99.1% | 282 ms |

The two BIG intervals run from PC 79DDh to FFF0h in the observed system mapping. They cover the launch path, including work outside the command processor. Four MHz numbers are clock equivalents. They do not predict the wall time of a particular machine, interrupt requests lost, or successful timer service. The observer injected no interrupts. The dispatch window includes the guest and return for a transient. No comparison here establishes when this behavior began. The earlier short-command improvement remains valid.

The source explains why the checks can be expensive. In the staged banked sources, launch.mac calls 4C12h for each 128-byte record. console.mac updates COMCRC on the source. system.mac reads the destination back through GET, computes RUNCRC and compares. This checks the copy and bank mapping as well as what was read. The CPX gate separately verifies a 2,048-byte overlay on a miss. The same CRC implementation runs for different contracts. The focused histogram does not apportion every call by caller.

**Priority one.** Retain the integrity guarantees. Compare faster equivalent CRC implementations and bounded opportunities for service at safe mapping boundaries. Require corruption detection on source and destination, error recovery and real device-backed measurement before accepting a change. A quicker CRC alone still leaves millions of T-states elsewhere in the longest interval. Do not enable interrupts inside a partially changed mapping or discard readback to win a benchmark.

## 2. CPX reconstruction has a repeatable first-use cost

| 63K MMS | First DIR /VER | Immediate repeat | After BIG | Next repeat |
|---|---:|---:|---:|---:|
| cpmsim, T | 9,493,453 | 191,008 | 9,493,453 | 191,008 |
| RomWBW, T | 14,729,716 | 430,920 | 14,729,716 | 430,734 |

Every one of the eight profiles showed the expensive path again after BIG. The same output and 311 bytes of measured helper traffic occurred on both paths. Transfer-helper time stayed at 27,699 T on cpmsim and 29,619 T on RomWBW. That rules out those helpers as the explanation for the difference. The cost is about 50 and 34 times the repeat respectively. It includes media access, verification, reconstruction and other first-use work. No claim assigns the entire difference to disk or RCP.

The 34-byte profile at 4FDEh–4FFFh and four 128-byte state records survive. The executable overlay occupies disposable memory, starting at 9000h on the linear 63K path or 8000h on the other path. The gate reads 16 records and verifies them before use when the chain is invalid. Keeping reconstructed executables there across a maximum COM would violate ownership. Keep reconstruction and rollback. Measure loader, verification, relocation and initialization separately before proposing a cache. A persistent extra bank would impose a hardware and storage cost on every user.

## 3. Command processing pays repeatedly for the same data

| Base 63K MMS | Read / write bytes | cpmsim changes | RomWBW changes | cpmsim helper / total T | RomWBW helper / total T |
|---|---:|---:|---:|---:|---:|
| REM TEST | 0 / 0 | 2 | 12 | 0 / 500 | 0 / 2,426 |
| ECHO LATENCY | 297 / 13 | 164 | 480 | 27,400 / 69,601 | 29,296 / 114,000 |
| VAR A=One | 885 / 522 | 736 | 1,704 | 130,583 / 196,691 | 139,295 / 266,530 |
| ECHO %A% | 293 / 9 | 160 | 440 | 26,666 / 62,526 | 28,514 / 96,974 |

A short assignment takes 14 helper calls. Its 1,407 bytes consist of 294 for expansion, 10 back, 10 for classification, 581 for a full command import and 512 exported. The default table and descriptor travel twice. A literal ECHO imports them too. Even PUSH and POP take the expansion path. The additional command import preserves raw spelling. Validation protects against malformed and externally modified state. Those requirements make simply removing the second call unsafe.

The two transfer PC ranges alone account for 66.4% and 52.3% of short VAR time. Counts exclude polling and work elsewhere. Four-byte transfers exchange frequent mapping changes for bounded private storage. A RomWBW observation counts changes of the two-register mapping, including intermediate states. A cpmsim observation counts bank-number changes. These counters are internally comparable per platform.

**Priority two.** Test skipping unnecessary imports for literal commands and carrying a single validated snapshot through an assignment. First identify mutation boundaries at BDOS, CPX callbacks, import, shell transitions, failure and warm return. Preserve alias expansion, quoting, raw case, invalid-table behavior and non-default bindings. A literal first token can be an alias. A search for a percent sign alone cannot establish eligibility.

## 4. Memory pressure is highly localized

Each entry in maps.json includes physical mappings, the component manifest with staging offsets and capacities, session ownership, final CCP writes, B2STAT spans and a Bank 2 reservation ledger. All interval ends in that file are exclusive. A component's image offset is not a runtime address. Many staged sections share space with later owners. Adding all component sizes gives a misleading result.

### Bank 0 and shared space

| Region | Ownership and constraints |
|---|---|
| Low kernel and boot through 1DFFh | Page zero, BIOS, storage and boot, transient helpers, launch and overlays. Staging changes ownership after installation. Console line storage also uses overlay scratch. |
| 1E00h–3FFFh | 8,704-byte host package with binding, dispatch targets, state pool, command services and work areas. The cold loader at 3DF6h shares the later command-list area. The package checksum and mapping bytes matter. |
| 4000h–6DFFh | Gateways, kernel, tables, BDOS, console, CPX profile, file and configuration services. Fixed MMS at 5600h in enabled builds. Use per-profile component limits. |
| 6E00h–73FFh | Switch work, stack regions, command stack 7000h–70AFh, session 70B4h–72FFh and load/boot stack ending at 7400h. The 588-byte session contains history, command list, variables and header. |
| 7400h to private split | Projection, logging, helpers, drive state and platform-dependent occupants. Examples include the pin helper at 7B20h and saved map at 7E00h. TCAP on cpmsim uses 8900h in the system mapping. Unresolved upper bytes remain reserved for audit purposes. |
| Application and common | 0100h to FD00h or F900h exclusive for transients. Shared overlays must retire before transfer. RomWBW 63K services map physical page 7 into both the second and fourth windows. Those aliases cannot be counted twice. |

The only **pattern-tested** space credited inside the released host is 197 bytes in spans of 49, 82 and 66. It is under the diagnostic's ownership. PR #140 expands this to 961 bytes with additional spans of 211 and 553. Its table grows by eight bytes elsewhere. The largest tracked span therefore rises from 82 to 553. Remove the corresponding diagnostic table entries before reassigning any span. No claim is made that these figures describe every free byte of Bank 0.

### Bank 2 outside the fixed split CCP segment

| Machine | Profile | Modeled span | Assigned | Unassigned | Largest interval |
|---|---|---:|---:|---:|---:|
| cpmsim | 63K plain | 36,864 | 24,933 | 11,931 | 7,168 |
| cpmsim | 63K MMS | 36,864 | 24,933 | 11,931 | 7,168 |
| cpmsim | 63K MMS + TCAP | 36,864 | 24,932 | 11,932 | 7,168 |
| cpmsim | 62K | 32,768 | 24,933 | 7,835 | 3,072 |
| RomWBW | 63K plain | 29,696 | 24,933 | 4,763 | 3,072 |
| RomWBW | 63K MMS | 29,696 | 24,933 | 4,763 | 3,072 |
| RomWBW | 63K MMS + TCAP | 29,696 | 26,724 | 2,972 | 1,024 |
| RomWBW | 62K | 32,768 | 24,933 | 7,835 | 3,072 |

Assigned includes the complete 8,192-byte CCP reservation. The unassigned figures are a static ceiling from the service ledger, not tested new allocations. Bank 2 on cpmsim 63K is a 36 KiB window, so its map cannot be extrapolated to a three-by-32 KiB machine. RomWBW 63K is capped at the alias of system F400h. TCAP additionally aliases D600h–DCFFh at 5600h–5CFFh. The largest common interval in these ledgers is 5200h–55FFh. No proposal should depend on using it until lifetime and collision tests pass.

Seven 768-byte service slots consume 5,376 bytes. The directory consumes 1,848 and transaction backup consumes 1,851. The admission ordinal protects stale callers. A slot that looks empty after retirement cannot casually be reused. Keep the 512-byte working carrier, alternate NDR and rollback ownership separate until interrupted transitions and callbacks demonstrate nonoverlap. The historical 3,712-byte input buffer has already been removed. Claiming that saving again would double count it.

### Inside Bank 2 at 3200h–51FFh

| Bytes | cpmsim | RomWBW |
|---|---:|---:|
| Assembler writes | 4,694 | 4,832 |
| Additional workspace envelopes held back | 1,924 | 1,924 |
| Unclassified gaps, 19 spans | 1,574 | 1,436 |
| Largest such gap | 411 | 371 |

The apparently empty portions include two 256-byte EPUSH frames, a 592-byte transfer window for the fallback binding, history workspace, raw input, monitor and descriptor scratch. The largest remaining interval ends at 4D00h. The current link explicitly caps the checkpoint block at 4C00h. Crossing that boundary requires a new allocation decision. Preserve the distinction between unclassified bytes and usable capacity.

**The fixed partitions are already a maintenance liability.** The dispatch loop occupies 242/256 bytes on cpmsim and 254/256 on RomWBW. The 63K cpmsim launch partition is full. The TCAP system partition has one byte left on cpmsim and none on RomWBW. The console has five left and the CPX gate one. The RomWBW loader has 74 and 45 spare bytes in its lower and upper sections. Its cold scan has 1,800 spare bytes within an area subsequently used for cache. This is a precedent for deliberate lifetime sharing, not permanent growth capacity.

## 5. Duplicates, apparently dead code and diagnostic overhead

The binary scan compared hash-matched components and both final CCP images on one driver disk per profile. It found 161 exact sequence pairs per profile, using a 24-byte seed with at least ten distinct byte values. These are overlapping matches with component-relative offsets. Neither their count nor the sum of their lengths measures recoverable RAM.

- **Real duplicate logic.** Bank 0 retains 530 bytes from V_READY to V_EXPAND exclusive at 360Bh–381Ch. Bank 2 reassembles this family in 530 or 539 bytes. P_RENDER uses the original validator and prompt substitution uses its lookup helpers. In all eight short assignments we saw two private validator entries and one host entry between consecutive dispatch endpoints, including the intervening prompt. The file helper contains related sequences too. Consider one maintained source and one coherent validation policy. Moving every lookup across a bank boundary could make it slower. No 530-byte saving is booked.
- **Real duplicate routine, limited payoff.** The same 28-byte CRC body appears in reader, manager, receiver, CPX overlay and variable-file helper. These have different lifetimes and mappings. Even a perfect five-to-one consolidation would save only 112 bytes across those images before gateways. The algorithm's runtime cost matters far more.
- **False positives.** 120 pairs come from the 16 native drive records. The NDR and damaged-candidate fixture share a prefix. Test patterns repeat. The matching switch, key and burst gates occupy 178 bytes per bank on cpmsim and 246 per bank on RomWBW. A processor changes instruction mapping mid-sequence. Removing a mirrored continuation can crash the system.
- **Possible remnants.** The original VAR code is partially overwritten by the new gates. For example, 3976h shares 26 bytes with the private implementation in the RomWBW image. A retained fragment is not proof of a reachable routine or safe reclaim. Check indirect jumps, binder fixups, error paths and live data before poisoning isolated ranges in a future experiment.
- **Diagnostic in the production path.** B2STAT still participates in command resolution ahead of CPX dispatch. Its host verifier and table consume 69 bytes plus the private selector path. It actively complements tracked bytes. The two invocations returned + then − on every profile. Prefer an explicit engineering diagnostic contract, with a way to verify the exact shipping image. Simply deleting the command would remove useful evidence.
- **Build-only complexity.** The full/register/selective experiments and the checkpoint implementation coexist in integration tools. Only the selected variant executes. Removing unused generator branches saves no resident bytes. The original launch and reader paths, historical study artifacts and compatibility interfaces must be classified separately. No other dead production routine has been certified removable.

## 6. Stacks and temporary ownership

| Sampled region | Capacity | cpmsim peak | RomWBW peak |
|---|---:|---:|---:|
| Bank 2 dispatch | 96 | 16 | 26 |
| Bank 2 editor | 80 | 14 | 24 |
| Bank 0 command stack, CCP PC only | 176 | 14 | 14 |

The earlier [broader cpmsim regression](evidence/2026-12-30-ccp15-correction/cpmsim.json) reached 24 bytes on the dispatch stack. Retain at least that observed high-water mark when comparing studies. The visible editor can run while an outer service call is suspended. Combining their stacks or shrinking them from these samples alone would be unsafe. The Bank 0 sample excludes deeper service calls. SP in a numeric range without the executing mapping and PC can give a false high-water mark.

The figures are observed depths. No formal bound is established for interrupt interleaving, deepest nested shells, driver callbacks, BDOS private stacks or recovery. Require guards and path-specific evidence before reassigning bytes. The disposable CPX staging area, active profile, rollback state and ECP context must remain distinct wherever their lifetimes intersect.

## 7. Build architecture and recommendation

The production link still starts with an 8,694-byte assembled host, patches fixed addresses, extracts source between labels, injects generated assembly and places separate fragments. integrate.py checks selected original symbols and write collisions. Those checks are valuable. They do not capture every live scratch address or every source replacement. The 43 lines containing .replace in integrate.py and repack.py illustrate sensitivity to unrelated source edits. The regression wrapper also rewrites scripts before execution. The release control rebuilt exactly, so fragility is a maintenance concern rather than evidence of a failed build.

An elegant result would make every mutable object have an identifiable owner, every shared interval have a documented lifetime, and every repeated instruction stream have a reason. Prefer a map generated from actual sections and symbols, with explicit overlays, measured margins and checks that reject undeclared overlaps. Keep a few bytes duplicated where locality or safe switching warrants it. Compare each simplification with an unchanged control.

Recommended order for owner review:

1. Investigate the CRC and service-latency paths independently of CCP relocation. Preserve integrity, warm return and storage recovery.
2. Keep reader retirement isolated as the first measurable simplification. Measure traffic reduction on literal, alias, assignment and import cases before selecting a new placement.
3. Replace fragile placement assumptions with explicit ownership and cross-checks. Reclaim only tested spans. Keep CPXs as the extension mechanism.
4. Revisit the number of banks only if a concrete remaining requirement cannot fit. This audit establishes no need for a fourth mandatory bank.

Phase A ends here. No redesign, deployment, independent assurance, merger or publication has been performed.

## Reproduction and limits

From the audit checkout use the existing verification kit, cpmsim source runtime and a prebuilt RC2014 USB source tree with its normal make target and matching ROM. Use separate writable scratch directories. The first build attempt could not open the kit disk through cpmcp at its original location. Staging the same input kit at a short temporary path resolved it. No release media was modified.

```sh
export PYTHONPATH=tools:tools/ccp15
bash tools/ccp15/build.sh "$KIT" "$NEW_BUILD"
python3 -B tools/audit16/ledger.py "$NEW_BUILD" "$RESULTS"
python3 -B tools/audit16/probe.py "$CP_SOURCE" "$NEW_BUILD/composed" > "$RESULTS/cpmsim.jsonl"
python3 -B tools/audit16/probe.py "$RC_SOURCE" "$NEW_BUILD/composed" "$ROM" > "$RESULTS/romwbw.jsonl"
FOCUS=1 python3 -B tools/audit16/probe.py "$RC_SOURCE" "$NEW_BUILD/composed" "$ROM" > "$RESULTS/focus.jsonl"
python3 -B tools/audit16/check.py "$RESULTS"
```

The checker also accepts docs/engineering/evidence/ccp16-audit as its only argument to regenerate the CSV from existing traces. Use normal Python with assertions enabled. Base 63 is MMS, plain 63 omits it, tc adds TCAP to MMS and base 62 is the fallback. The observer is pinned to this host. Revalidate all PCs against the link before reusing on other builds.

Each JSON line contains the profile, command, first reply and event strings. M starts with bytes and calls in each direction, cumulative dispatch/editor/host sampled depths, cumulative host and private V_READY entries and helper T-states. It ends in the original cycles.h or gap.inc fields. G gives the overlapping eligibility interval and tail measures. L in the focused replay gives previous and current map/PC, interval T-states and 16 instruction address bins of 4 KiB each plus two separate bins for system-mapped 1199h–11B4h and 818Fh–81AAh. The bins charge the preceding instruction and sum to the interval. The final probe also emits L on ordinary RomWBW replays. The original matrix predates that extra logging. Small timing variation is expected. The primary observer window starts at 25E7h and ends at 4994h in Bank 0. Helper time covers 5100h–51FFh in Bank 2 and 3920h–398Fh in the two participating banks. Original sources are in tools/ccp15. The actual placement of all dynamic owners cannot be inferred by scanning linked bytes.

Input SHA-256 values for observer reproduction

- cpmsim simz80.c — 8f27786b283c14b23f6d876b36f46f1a9b9faab03a13087eb83f97b60d35b752
- RC2014 rc2014.c — 65491d1fe58026746a81f2f208282197f42e6f82771a8a41f384fd76b3780fb7
- RCZ80_std.rom — d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb

Residual limits include incomplete proof of indirect reachability, runtime lifetimes, stack worst cases, physical device behavior and timing outside the defined probes. No byte classified only by absence of an observed owner is authorized for reuse.
