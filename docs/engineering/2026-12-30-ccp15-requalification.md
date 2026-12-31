# Dynamic CCP → Engineering Assurance — correction requalification

**31 December amendment.** Synthetic IM1 results show CPU entry only. RomWBW printed `BAD INT` and the output disturbed later timing. For timer service use the [paired CTC handoff](2026-12-31-ccp15-ctc.md).

Review [the corrected implementation at d7da69383c704cf98d67a91b7d84f14bb6b00f57](https://github.com/CPMArchives/BetterCPM-Banked/tree/d7da69383c704cf98d67a91b7d84f14bb6b00f57). The follow-up evidence commit changes documentation and evidence only. The baseline remains Banked 1.4.1 at b9311a6366d6393922a3a9df5575f0f3ae0881c0. The previous split before correction is 31c823449cb54732817dd80496a963fbf71267cd.

Use the [correction report and reproduction procedure](2026-12-30-ccp15-latency.md), [raw data](evidence/2026-12-30-ccp15-correction), [corrected matrix](evidence/2026-12-30-ccp15-correction/matrix.json) and the [original acceptance scope](2026-12-30-ccp-assurance.md). The original matrix and performance observations describe the earlier split. Assess the correction independently against the [authorized handoff](https://github.com/CPMArchives/BetterCPM-Banked/blob/4b69349fc6a1219cfe2e71ee43705fb28eec9093/docs/engineering/2026-12-30-ccp15-correction.md).

## Developer evidence completed 31 December 2026

The collector validated the preserved runs for all eight profiles after workspace reconnection, including both outstanding RomWBW MMS runs. All 20 composed images matched the [pinned SHA-256 manifest](evidence/2026-12-30-ccp15-correction/images.json). No emulator run was replaced during aggregation. The corrected matrix SHA-256 is `0f13739e4478ea189199873675747bc526965e682564c0e5e9abb381a444791c`.

| Profile | cpmsim | RomWBW |
| --- | --- | --- |
| Plain 63K | Pass | Pass |
| 63K MMS | Pass, 512 bytes | Pass, 506 bytes |
| 63K MMS with TCAP | Pass, 512 bytes | Pass, 506 bytes |
| 62K fallback | Pass | Pass |

Both RomWBW selector paths passed. The cpmsim probes covered five invalid history descriptors and retry when both segment copies were unavailable. Recheck maximum and oversized COMs, seven RSXs and eighth refusal, startup and dynamic CPX lifecycle, state across replacement and interrupted initialization, both stacks, editing, history, monitor and integrations. Retain the existing driver and MMS qualification scope.

## Independent review requested

Use the paired command order and fresh copies. Distinguish total command execution from the longest complete interrupt gap intersecting each dispatch. Confirm raw spelling, validation of the entire table including padding, error recovery and mapping safety during input. Compare the corrected build with the released control and the original split.

| RomWBW measurement in T-states | 1.4.1 | Original split | Corrected |
| --- | ---: | ---: | ---: |
| Short VAR dispatch | 43,553 | 462,000 | 266,530 |
| Short VAR complete gap | 84,716 | 573,803 | 34,372 |
| Later 70-character VAR dispatch | 80,411 | 516,799 | 334,448 |
| Later 70-character VAR complete gap | 136,320 | 643,348 | 34,244 |

The timing checker confirmed smaller gaps for all 17 paired RomWBW cases. Dispatch still took longer than 1.4.1. The cpmsim evidence measures dispatch only and establishes no finite full interrupt gap. At 4 MHz the additional CPU time for these two RomWBW VAR examples would be about 56 and 64 ms. These conversions exclude input and prompt redraw.

| Stimulus across three arrival phases | Control observed | Corrected observed |
| --- | ---: | ---: |
| 1,200 baud | 45/48 | 48/48 |
| 9,600 baud | 13/48 | 39/48 |
| 100 Hz synthetic IM1 (CPU entry only) | 45/48 | 48/48 |
| 500 Hz synthetic IM1 (CPU entry only) | 11/48 | 15/48 |

Review sequence gaps, overwrites, coalescing and maximum delays on both builds. Report blockers and residual risks to the Coordinator and return corrective findings to Dynamic CCP. The owner supports the CPU performance trade-off subject to independent qualification. This does not authorize release or waive assessment of lost events.

## Reproduction boundaries

Run from a clean checkout with the existing kit and the two emulator labs described in the original engineering instructions. Use the default corrected composition.

```sh
unset BCPM_TRANSFER BCPM_CCP15_FAST
bash tools/ccp15/build.sh "$KIT" "$OUT"
bash tools/ccp15/verify.sh "$OUT" "$PLATFORM_LAB" "$RAW_KEY_LAB"
python3 -B tools/ccp15/evidence.py "$OUT" > "$OUT/matrix.json"
python3 -B tools/ccp15/timing/check.py docs/engineering/evidence/2026-12-30-ccp15-correction
```

Developer runs used isolated profile processes concurrently and validated their individual terminal markers and input hashes. The serial verification script exercises the same cases. The raw-key laboratory used an optimized local compile of the prior patched emulator and CPU source. The original release driver harness used its own laboratory. The input correction is host-side. ROM SHA-256 was d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb.

Verify the complete interrupt intervals independently, including entering and leaving the observation window. Check the interrupted mapping, private stack and firmware vector discipline during command and editor transfers. Review the direct ACIA injections and the synthetic periodic interrupts separately from actual device operation. Serial loss at 9,600 baud and coalesced requests at 500 Hz remain visible.

The Coordinator controls sequencing and release authorization. Production merger and publication remain on hold. The originating Engineering Assurance thread owns the independent verdict. The 1.6 architecture investigation remains separate.
