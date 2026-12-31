# Banked 1.5 corrected CCP | Independent Engineering Assurance

31 December 2026 · Dynamic CCP and Programme Coordinator

**Scoped PASS for the latency correction. Keep production merger and publication on hold.** The correction removes the measured dispatch regression on the paired RomWBW workloads. It costs more CPU time than Banked 1.4.1, as anticipated. No device service guarantee follows. The owner accepted the CPU cost subject to this review. Acceptance of lost events remains a separate release decision.

Reviewed [PR 130](https://github.com/CPMArchives/BetterCPM-Banked/pull/130) at 75e93449b564f94187ce9a379654c497cff0d43b. Its delta from d7da69383c704cf98d67a91b7d84f14bb6b00f57 consists of the handoff, decision candidate and matrix. The original split is 31c823449cb54732817dd80496a963fbf71267cd. The released control is Banked 1.4.1 at b9311a6366d6393922a3a9df5575f0f3ae0881c0. Scope is the split command host and its integration boundaries. No 1.6 changes were evaluated.

## Findings for Dynamic CCP

| RomWBW 63K base, T-states | 1.4.1 | Original split | Corrected |
|---|---:|---:|---:|
| Short VAR dispatch | 43,553 | 462,000 | 266,530 |
| Short VAR longest overlapping gap | 84,716 | 573,803 | 34,372 |
| Later 70-character VAR dispatch | 80,411 | 516,799 | 334,448 |
| Later 70-character VAR longest overlapping gap | 136,320 | 643,348 | 34,244 |
| Largest overlapping gap across 17 commands | 136,320 | 643,348 | 35,178 |
| Largest separate interval between commands after first dispatch | 284,768 | 355,904 | 285,107 |

The last row is a separate finding. The corrected interval between commands is 339 T-states longer than the control. In the additional table trial the interval ran from 79DDh to FFF0h in mapping 3332h. It includes work outside dispatch and cannot be attributed to one subsystem by this observer. The 34,372 figure must not be used as a system-wide upper bound. At 4 MHz the short and long VAR dispatches add 55.7 and 63.5 ms versus 1.4.1. The corresponding corrected gaps are about 8.6 ms each. These are conversions, excluding prompt and input time.

All 17 complete gaps improved relative to the release. The original observer replay reproduced both load traces byte for byte. Three corrected dispatch counts varied by 186 T-states without changing the replies or complete gaps. A separate observer timed successive eligible instruction boundaries including the preceding and following boundary. It repeated the VAR results on all three builds. No sampled eligible boundary occurred in the relocated Bank 2 code. The four-byte transfer gates switch back before stack use. The checkpoint uses the ordinary service stack or the suspended editor stack and the firmware status wrapper. Sampled eligible Bank 0 boundaries had the firmware vector installed. Vector bytes at dispatch entry and exit agreed. Extended load traces checked actual IM1 entry at 0038h with the expected vector and two-byte stack push, including entries during firmware execution. No entry used the CCP private stack bands or Bank 2. This does not establish NMI behavior.

A separate 51-command sequence grew the variable table to 241 used bytes. The largest overlapping gap rose to 80,781 T-states versus 217,147 on the matched control. Every paired result matched and no dispatch gap regressed. Directly changing only the final padding byte in disposable emulator RAM triggered VAR reset on both sparse and crowded tables. The following lookup reported undefined, the padding returned to zero and fresh assignments worked. Mixed-case values, expansion overflow and recovery were preserved. An unexpected descriptor base or capacity selects the full transfer by source inspection.

## Device limits for the Coordinator

Each cell gives control → corrected delivery. The serial model uses an unbuffered line feeding a one-byte ACIA receive register, 8N1. Timer figures count acceptance of one-deep synthetic IM1 requests. The models use guest-cycle scheduling at the fixture's nominal 7.372 MHz.

| Workload | 1,200 baud | 9,600 baud | 100 Hz | 500 Hz |
|---|---:|---:|---:|---:|
| Original 3 × 16 | 45 → 48 | 13 → 39 | 45 → 48 | 11 → 15 |
| New phases 4 × 32 | 126 → 128 | 74 → 100 | 126 → 128 | 35 → 40 |
| Populated table 4 × 32 | 119 → 128 | — | 121 → 128 | — |
| Four REM lines 2 × 32 | 62 → 64 | 33 → 49 | — | — |
| Longer periodic 2 × 256 | — | — | 510 → 512 | 136 → 140 |

**Corrective finding for Dynamic CCP — the synthetic timer test cannot qualify timer delivery.** The fixture requests IM1 without asserting a corresponding timer peripheral. The counter increments before CPU entry. Each accepted request in the captured timer-only replays corresponded to a RomWBW `+++ BAD INT` diagnostic. The short replay gave 56 diagnostics on 1.4.1 and 63 on the correction. The 256-event tests gave 646 and 652. The CPU entered the expected vector, but an unclaimed request runs the firmware diagnostic path. The diagnostic itself changes the workload. See RomWBW 3.6.0 Source/HBIOS/hbios.asm, HB_IM1INT and HB_BADINT, lines 1527–1548 and 7397–7419.

At 2,048 scheduled 100 Hz events the control and correction accepted 2,044 and 2,045, respectively, with equally many diagnostics. Neither returned the expected prompt within the test timeout. This reproduced on both builds and does not establish a CCP hang. Do not use these counts as timer callback throughput. Add a registered device-backed test that counts requested interrupts, handler entry, acknowledgment, return and missed deadlines. Fail the device test on any unexpected interrupt diagnostic. Keep synthetic entry tests separately labelled.

An additional non-injecting observer scheduled one-deep virtual requests over 150,978,560 T-states starting at dispatch. It cleared each pending request at the next eligible instruction without running an ISR. Across command and editor activity, 47 of 2,048 nominal 100 Hz events coalesced on the candidate versus 51 on the control. At 500 Hz, 1,894 of 10,240 coalesced versus 1,949. Candidate peak wait was 283,659 T-states at both rates. The small numerical differences are workload observations, not statistical evidence of a change in sustained throughput. This test independently rules out inferring continuous 100 Hz readiness from the short sample. It cannot measure real callbacks.

The original corrected peaks for surviving bytes were 24,284 and 27,752 T-states at 1,200 and 9,600 baud. A short delay for surviving bytes can conceal extensive overwrites. The editor matched serviced bytes in the alphabet trials. The REM trial verified register reads and subsequent variable recovery, without assuming that every injected line executed. A first attempt to check recovery raced the terminal redraw on both builds. Waiting for terminal output to drain before the follow-up command resolved that harness issue. Those preliminary attempts are excluded.

At 500 Hz the nominal interval is 14,744 T-states. In the 256-event trials 372 of 512 candidate requests coalesced. The peak accepted delay was 54,995 T-states. These synthetic measurements do not establish CTC callback delivery. Actual TICKS service was exercised separately. Keep serial overruns, timer coalescing and the longer between-command gap explicit in the release decision. If lossless 9,600 baud or 500 Hz is required, return the correction for further work. No such guarantee was established on either build.

## Functional requalification and limits

All 20 composed image hashes and five comparison inputs matched. The independently collected eight-profile matrix is byte-identical to the developer matrix, SHA-256 0f13739e4478ea189199873675747bc526965e682564c0e5e9abb381a444791c. Plain 63K, 62K fallback, 63K MMS and 63K MMS with TCAP passed on both platforms. The dual selector, cold fallback, retry, history descriptor faults, maximum and oversized COM, startup and CPX lifecycle, seven RSXs and eighth refusal, monitor, editing, stacks, nested shells, ECP, associations and TCAP passed. Each RomWBW driver trial logged ten CTC requests and TICKS pass, pass, expected failure after removal. MMS measured 512 bytes on cpmsim and 506 on RomWBW where active.

Independent probes on all eight profiles verified four 124-byte state records, failed and interrupted swaps, compaction, reuse, same-name COM suppression until unload and rejected readers. Both base MMS profiles passed separate size and schema checks across a maximum COM. Layout checks confirmed the eight reclaimed extents and 197 spare bytes. cpmsim stack and cycle tables matched, with maxima of 24 loop and 14 editor bytes. The regression gate row recorded 146,868 changes, 1,874,640 Bank 2 instructions and 677,498 gateway instructions versus 139,780, 1,821,480 and 627,882. The delta is unexplained. Eligibility counts stayed zero. No finite cpmsim interrupt gap is claimed.

The test used the pinned z80pack and EmulatorKit revisions in the handoff, unmodified RCZ80_std 3.6.0 and disposable disks. Linux cpmtools wrappers omitted the raw format switch, the driver-only cpmsim used PIPES with the private AUX reader, and the observer build omitted macOS signing. Profiles ran concurrently on separate media. No physical hardware, release packaging, unrelated OS components or 1.6 work were qualified.

## Trace guide

Use the [reviewed reproduction instructions](https://github.com/CPMArchives/BetterCPM-Banked/blob/75e93449b564f94187ce9a379654c497cff0d43b/docs/engineering/2026-12-30-ccp15-requalification.md). The supplemental files alongside this report include the event counts, observer sources and the paired interrupt counts and selected traces. For the extended tests use a private built RC2014 source tree as obsbuild, put the observer files under ea and run bash ea/makeobs with the include stem. Set PYTHONPATH to the candidate tools. Run each Python harness with the matching emulator, ROM and fresh 63-basic drivers.img, then repeat on corrected base 63K. The trace harnesses take a fourth argument for the output prefix.

Pair windows.py and table.py with their namesake observers, stress.py and dense.py with stressload, flow.py with streamload, longtrace.py with longload, continualtrace.py with continualload and passive.py with opportunity. The fulltrace.py replay uses the developer load observer. D records elapsed time, eligible boundaries, Bank 2 eligibility, sampled Bank 0 opportunities, vector and private stack exceptions, stack extrema, vector snapshots and the separate maximum since the prior dispatch. Discard the first inter-command value because it includes boot. G gives the longest complete overlapping gap, its signed start relative to dispatch and time through the first eligible boundary following exit. ENTRY logs the page pair, PC, SP, vector, resulting PC and stack-push check. The supplementary metrics show delivered, missed, peak delay and independently traced entries. Zero traced entries on the original load fixture means it did not log that field.

Engineering Assurance recommends retaining the correction. No new functional blocker was reproduced. Timer service qualification remains open until a device-backed workload measures actual service. The Coordinator should carry these limits into the release decision. No approval to merge or publish is implied.
