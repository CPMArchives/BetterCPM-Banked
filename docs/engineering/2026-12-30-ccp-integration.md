# Banked 1.5 CCP integration

30 December 2026. Experimental developer build from [Banked 1.4.1](https://github.com/CPMArchives/BetterCPM-Banked/releases/tag/banked-v1.4.1) at b9311a6366d6393922a3a9df5575f0f3ae0881c0. No release or independent qualification is claimed. Use disposable media only.

The [assurance handoff](2026-12-30-ccp-assurance.md) maps the acceptance criteria to the [final developer matrix](evidence/2026-12-30-ccp-matrix.json). Earlier results below document the development sequence and are excluded from the final totals.

## What was integrated

The [roadmap](BANKED-1.x-ROADMAP.md) and [scope decision EDR-1155](https://github.com/CPMArchives/BetterCPM/blob/ccceda43c24bb798d4ba5e2a56cd16770e161181/docs/engineering/decisions/accepted/EDR-1155.md) describe the programme. The trial continues the placement and reconstruction work in PRs 82, 84 and 85. The Function 176 comparison from PR 108 supplies the six expected service replies and two DIR identities for the compatibility replay. PRs 112, 115 and 117 informed the mutable record trial. Unlike the dedicated bank experiment in PR 116, this uses the streaming receiver from PR 118 and the split host developed through PRs 119, 121 and 122. No experimental branch was merged wholesale.

The opt-in build stages shells, associations, optional TCAP and the released drivers before changing the layout. Compact and extended carriers share seven allocation slots. Classification now checks the validated carrier length, since page number no longer indicates format. Group validation still excludes hardware. Rejecting standalone hardware as a group broke the RTC in the first trial.

## Ownership and entry points

All ranges below are hexadecimal, with an exclusive upper bound. These are private experimental addresses. The 8,704-byte CCP container stays the same size. Relocation recovers space *inside* it.

| Bank 0 interval | Bytes | Owner |
| --- | ---: | --- |
| 218D–23A9 | 540 | Four 128-byte state records and 28 reserved bytes |
| 23AD–243F | 146 | Profile mutation checks and indexed exchange |
| 245C–248D | 49 | Diagnostic |
| 2493–2566 | 211 | Reader installer |
| 2636–2688 | 82 | Diagnostic |
| 288A–2AB3 | 553 | Reader selector, live record at 298A, staging at 2A0A and padding |
| 3990–3AD0 | 320 | State access and retirement |
| 3C3F–3C81 | 66 | Diagnostic |

The initial 1,967 bytes had a 553-byte largest extent. Before exchange support, reservations covered 1,624 bytes, with 343 bytes left across four regions. The exchange host reserves 1,770 bytes. B2STAT checks and complements the remaining 197 bytes across three regions. The largest is 82 bytes. Padding inside reservations has no other owner. The Bank 2 segment owns 3200–5200 for the dispatcher, variable handling, editor, monitor, history, display, switching code and scratch. The handler slots start on pages 01, 04, 07, 0A, 0D, 20 and 2B. See the bounded stack and interrupt observations below.

Cold entry reads B2HI.SYS or B2LO.SYS from A0 and checks the 8 KiB segment before copying it to Bank 2. On error it tries the matching .BAK file with the same CRC. Both copies must match the host. Preserve the original disk when experimenting. If neither copy works, rebuild the disposable image from matching inputs and reboot. The retry prompt is for a repaired source. It does not make a live disk swap safe.

## Trial interfaces

Use CPX LIST, CPX LOAD name and CPX UNLOAD name. RCP.CPX is first in the tested boot profile. Three more test packages fit the four-entry profile. Image reconstruction still uses the backing files. The state service consumes no optional RSX admission. During command dispatch a trusted package may call 3990h with HL pointing at its uppercase eight-byte space-padded stem, DE a nonzero schema and B a size from 1 through 124. Carry reports failure. On success HL addresses zero-initialized or retained bytes for that invocation. Do not retain the pointer across calls into another command or a change of profile. Schema or size changes reset the record. Explicit unload compacts later records and clears the retired tail. The host uses 3993h internally. This cooperative lookup does not isolate malicious packages. The pending transaction protocol below covers initialization failure and interrupted replacement. Session definitions are shared with nested shells.

CCP MINI selects a trusted A0 file MINI.CCP. CCP DEFAULT restores the built-in reader. The file comprises one 128-byte record containing BCP, version byte 1, code assembled for 298Eh and a big-endian CRC-CCITT over the first 126 bytes with initial value FFFFh. The built-in reader is callable at 1EB0h. It returns the count at 3CF7h followed by the line at 3CF8h. MINI maps SHOW to ECHO and returns to shared processing. A rejected file leaves the previous reader active. The selector is cleared before copying and set after copying. This is a replacement for command acquisition only. The [offline CCP format](2026-12-28-current-ccp.md) is separate. CRC does not establish trust.

The released cpmsim 63K driver control recognized VAR /SAVE, /LOAD and /MERGE. EPUSH, EPOP, PUSH and POP each returned a question mark. The 1.x roadmap describes these commands, but the release source has no handlers for them. The owner has since included both stacks in 1.5. The VAR file handler distinguishes plain v1 and marked v2 tables. Alias marks alone do not demonstrate protection.

## Independent session stacks

EPUSH saves the full 256-byte variable and alias owner table. EPOP restores it without changing the current drive or user. The two snapshots occupy Bank 2 at 3990–3A90 and 3DF6–3EF6. These are different physical bytes from the identically addressed Bank 0 state routine and command line. PUSH records the drive and user. POP selects the drive before restoring the user and consumes the entry only after a successful selection. Eight location pairs and both depth counters share the command handler allocation at 4D00–4EB0. Neither stack requires a file or an RSX. Both start empty on cold entry. Full and empty operations report an error. These zero-argument commands operate on the current session. The trial does not snapshot the named directory database, search path or history, or establish shell-local ownership.

## Reproduction

From the repository root with the existing driver study prerequisites, a fresh output directory and the same input kit, run the following commands.

```sh
bash tools/ccp15/build.sh "$KIT" "$OUT"
bash tools/ccp15/verify.sh "$OUT" "$PLATFORM_LAB" "$RAW_KEY_LAB"
python3 -B tools/ccp15/evidence.py "$OUT"
```

Only use the composed images. Intermediate profile images have a BIOS unload hook without its matching host. The script rejects mismatched build settings. The release emulator lab supplies the driver harness. The raw key lab uses RC2014/rc2014-usb and the unchanged RCZ80_std.rom. The trial used a staged EmulatorKit build with the corrected serial and host input paths. A clean pinned rebuild of the script remains to be confirmed. The host previously turned Ctrl-J into CR. Raw mode must also disable input CR/LF translation so physical Enter continues to work. Send CR explicitly when automating Enter.

The eight single-profile builds are 62K, plain 63K, MMS 63K and MMS 63K with TCAP on each platform. The driver media check distinguishes a genuinely absent installer from an unexpected change in an MMS profile. RomWBW trials use disposable media and the existing MD0 release and MMSINIT procedure. These remain opt-in driver builds. The selector test pairs the two complete base profiles on a disposable RomWBW slice. It covers automatic 63K and manual 62K selection, independent of distribution packaging.

## Limits of the developer checks

The driver harness exercises port and IRQ paths. The command tests separately cover paused and resumed nested shells, active-service removal refusal, associations, ECP, TCAP, the original CPX regression commands and profile transactions. The new reader is a trusted command acquisition module. Existing offline installations remain separate. Neither arbitrary hardware interrupts nor all third-party carriers have been simulated. Keep production merger and publication on hold.

## Measured cost

[Guest counter results](evidence/2026-12-30-ccp-cost.json) cover identical cpmsim base 63K commands after acquisition, beginning at Bank 0 CCP_REM (25E7h) and ending at the next ECP_RESUME (4994h). The second execution of each command gives these T-states.

| Command | 1.4.1 control | Split | Optional shorter import |
| --- | ---: | ---: | ---: |
| REM test | 351 | 500 | 500 |
| ECHO latency | 41,318 | 138,783 | 76,876 |
| VAR a=One | 44,861 | 351,223 | 289,058 |
| ECHO %A% | 34,977 | 132,098 | 69,847 |

The regular split path switches banks 1,842 times on ECHO latency. The optional import reduces that to 626. The remaining cost is substantial, especially for VAR. BCPM_CCP15_FAST=1 enables the experiment. It is off for the principal matrix. This is an emulator instruction counter, excluding editing and the next prompt. The earlier host latency comparison of 9.41 and 9.56 ms per ECHO included PTY echo and scheduling on the pre-stack trial. It cannot establish CPU cost.

The existing cpmsim stack observer used the 1.4 packaged runtime sources with only the unused srctools copy omitted from the host builder. The observed bands were 2E00–2E50 for the editor and 2E50–2EB0 for the command loop. The cpmsim 63K session, stacks and release regression workloads reached respectively 14, 16 and 18 bytes on the loop stack and 6 bytes each on the editor stack. These are observed depths. No interrupt was injected. To repeat the cycle measurement, substitute cycles.h for the observer header when building a second private simulator and pass its binary, the control drivers.img and the trial drivers.img to cycles.py with PYTHONPATH=tools.

## Rollback and additional integration

[Preliminary evidence](evidence/2026-12-30-ccp-preliminary.json) identifies the source for each run. The initial matrix used the pre-stack host and separate stack images. Do not combine those results as a single production pass.

The next trial reserves 3A80h inside the state service for append publication and 3ACFh for the one-based first pending index. A pending suffix is accepted after successful initialization. If reconstruction fails, the overlay restores the earlier count after cleanup and consumes the triggering command. The next dispatch rebuilds the committed prefix. The installer still validates the on-disk carrier before invoking the profile service. The callback failure is reported at reconstruction time. The negative fixture also supplies a same-named COM to distinguish cancellation from accidental fall-through. All eight profiles passed that fixture. The control executes the COM after explicit CPX removal. This recovery does not restore a backing file changed outside the profile service.

For the RomWBW comparison, replace the single call to Z80ExecuteTStates in the private RC2014 build with the contents of romcounter.inc. Run romcost.py with the instrumented binary, stock ROM and each disposable base 63K driver image. The counter repeats the library execution loop and samples the same two service boundaries as the cpmsim counter. The trial includes pending profile support. No MMS activation or CTC setup was performed during timing. No interrupt occurred within the sampled Bank 2 command region. The final counter excludes the shared 2E50h endpoint. It observed 14 loop bytes and 6 editor bytes on this short workload. It cannot distinguish an editor entry from complete loop-stack consumption at that endpoint.

| RomWBW command | Control T-states | Trial T-states |
| --- | ---: | ---: |
| REM test | 351 | 542 |
| ECHO latency | 63,278 | 199,425 |
| VAR a=One | 43,553 | 462,000 |
| ECHO %A% | 47,196 | 182,831 |

## Profile transactions and interrupted entry

The first pending-profile build withdrew an invalid new package when its initializer returned an error, but repeatedly invoked an initializer that took a BDOS warm boot. In that trial a new request for CPX LIST never reached the manager. The next overlay records callback entry in bit 7 of 3ACFh. Reentry clears the marker and withdraws a pending change before attempting the committed profile. The failing initializer is never assumed to have completed. This restores the profile, not arbitrary external side effects of a callback.

The exchange build additionally uses bit 6 and a zero-based slot index in the same byte. The previous eight-byte stem is saved at 3AB0h. The manager preflights the proposed chain with the new carrier in its requested position. It refuses duplicate names and missing candidates. A valid exchange records the previous name, sets the marker and publishes the new name in the same slot. Normal return clears that slot's mutable record only after successful initialization. Failure or interrupted initialization restores the old stem and retains its record. This operation has no disk rename or overwrite step.

The matched manager calls Function 176 with a 12-byte request. Byte 0 is version 1, byte 1 is operation 3, byte 2 is the zero-based position and byte 3 is zero. Bytes 4 through 11 hold the uppercase, space-padded candidate stem. The existing operations 0, 1 and 2 remain enumerate, load and unload. Return zero on an accepted request and FFh on refusal. The result describes the profile request. Callback success is known only after reconstruction. Use the manager for carrier checks. Old images and unmatched guests must not call the new operation.

During development a misplaced helper interrupted the overlay CRC routine. A second staging error let the new manager use the old preflight. Neither build is a test result for the corrected exchange. The trial checks rejected candidates before exchange, the recovered state after both failure modes and successful exchange without a spare slot. See the [user guide](../user/CCP-15-TRIAL.md) for invocation and recovery.

## Host observer

The cpmsim observer in gates.h checks instruction boundaries between entries to the relocated command loop using the emulator's IFF and EI-deferral state. Its counters are cumulative. An eligible boundary would indicate that a maskable interrupt can enter that region. A count of zero does not prove a bound for pending-interrupt latency, NMI behavior or untested instruction paths. The RomWBW driver fixture uses the release CTC ticks test with IRQ delivery enabled.


### Interrupt latency

[Instruction observations](evidence/2026-12-30-ccp-observers.json) report the largest gap in T-states between eligible boundaries, clipped to the dispatch window. The four commands on RomWBW gave the following results.

| Command | 1.4.1 gap | Split gap |
| --- | ---: | ---: |
| REM test | 351 | 542 |
| ECHO latency | 26,491 | 162,447 |
| VAR a=One | 43,553 | 462,000 |
| ECHO %A% | 27,457 | 162,901 |

VAR ran for the entire observed interval with no eligible boundary on both builds. The split raises that interval by a factor of 10.6 on RomWBW. At an illustrative 10 MHz the new interval alone would take 46.2 ms. A pending peripheral may need to wait longer than the measured window. The measurements do not establish a worst-case duration. On cpmsim the six workloads recorded zero eligible boundaries in the sampled relocated region, paired gates and monitored mutation ranges. Those ranges overlap, so do not sum instruction counts. Ordinary maskable interrupts could not interleave there on the sampled paths. The warm-boot fixture exercises explicit loss of control during initialization separately.

### Layout checks and remaining opportunities

The linker checks every write to each physical bank against prior writes, the two environment snapshots, the Bank 2 persistent-data transfer buffer at 4EB0–5100 and the Bank 0 active and staging reader records. Relinking with these checks produced identical composed images for all eight profiles. These checks supplement the assembler's per-routine bounds and the B2STAT runtime probe. They do not infer that every unwritten byte is available. The transfer buffer is a copy of 70B0–7300 in Bank 0. Read and write gates execute at corresponding addresses in both banks.

The 1,967-byte result is gross recovery relative to the original host. Net space outside the assigned features is 197 bytes, with no reduction in the disk slot or increase in TPA. The next candidates would be command expansion dependencies and more of the resident loader. Moving handlers that repeatedly access the original data would add transfers to an already expensive path. Keep the shared command environment, transient launch and recovery entry points in Bank 0 for this composition. No fourth bank, extra RSX slot, RAM disk or MMS allocation backs these records.


### Console pacing

On the same RomWBW host the generic terminal helper sends control bytes without waiting for a redraw. Sending echo casX, Backspace and e through that helper returned casXe on all three control runs and all three split runs. Reproduce with burst.py using the same arguments as romcost.py and the uninstrumented emulator. The result demonstrates a pre-existing input limitation under automation. It does not identify which layer lost the key. The separate boundary test waits for each redraw and requires case after Backspace and Reset after Ctrl-X. Both passed on the two MMS profiles per platform. The forward-history check also waits for each redraw and requires the selected command to execute. Avoid inferring sustained typeahead performance from paced tests.

### Reproducibility and startup

A second build in a fresh directory with the same inputs reproduced [all 20 composed disk images](evidence/2026-12-30-ccp-images.json) byte for byte. These hashes identify unmodified inputs to disposable tests. The fault and fixture copies intentionally differ. The selector slice has its own hash. This is a same-toolchain reproduction. It does not qualify distribution packages.

The production startup sequence dispatches commands before the first interactive prompt. Cold entry requests RCP, and the first external lookup reconstructs the package chain. The startup fixture places an observable public carrier in the RCP position on a private copy. Its initialization and shutdown emit 7 and g respectively. Both must appear before the first keyboard command. Typing RCP must then invoke the carrier. The ordinary regression retains the actual RCP and verifies resident DIR, explicit transient DIR, removal and restoration. The historic Function 176 sequence matches the six service replies and both DIR identities from PR 108 on both base 63K images.

For lifecycle entry points and calling conventions see the [programmer guide](../programmers/Banked-15-CCP.md). The original [runtime description](2026-12-28-banked-cpx-runtime.md) remains historical evidence. The new protocol supersedes its behavior on pending initializer failure.
