# Feasibility handoff — move the CCP alone into Bank 2

28 December 2026 · BetterCP/M Banked · follow-up to [PR #116](https://github.com/CPMArchives/BetterCPM-Banked/pull/116)

**Assignment for the CCP feasibility thread.** Determine whether the full default CCP can share Bank 2 with resident services on cpmsim and RomWBW while RCP.CPX and all other CPXs continue to reconstruct in their existing command area. Build an isolated prototype and measure the net space returned to Bank 0. Keep the three existing core owners. A fourth bank, borrowing RAM-disk storage or making MMS mandatory would defeat the purpose of this option.

The owner authorized investigation. Proceed autonomously through measurement, implementation in disposable builds, testing and reporting. Preserve the existing study and control images. No production merge, deployment, release or change to the minimum hardware configuration is authorized.

## What must remain true

- Retain existing CPX binaries, carrier validation, ordered four-name profile, reverse shutdown and reconstruction after transient execution or monitor retirement. RCP.CPX retains its 8,192-byte runtime allocation outside the proposed CCP placement.
- Preserve NDR at S0 and **all seven optional RSX admissions** at S1–S7, including extended carriers, replacement, retirement and cold-boot reset. Count SHELL and any optional state provider against those seven when installed.
- Keep resident MMS at or below **512 bytes**. Current enabled builds use 512 on cpmsim and 506 plus six padding bytes on RomWBW. Account separately for every added stub, stack, buffer and common byte.
- Retain **63K TPA** through FCFFh and **62K fallback** through F8FFh on both machines. Test plain boots and actual MMS activation. Preserve the existing fallback selection.

## Start with the limiting case

Use [main f4a66c59](https://github.com/CPMArchives/BetterCPM-Banked/tree/f4a66c59be1e3c811e97d641c0565509961434fb) as the comparison baseline. Pin actual revisions and reconcile later changes. Reproduce the [placement audit](https://github.com/CPMArchives/BetterCPM-Banked/blob/fb122c0684b8b8e2bce06ff9c4645ba5a90e8fff/docs/engineering/2026-12-28-ccp-placement.md#follow-up-on-sharing-bank-2) and [address ledger](https://github.com/CPMArchives/BetterCPM-Banked/blob/fb122c0684b8b8e2bce06ff9c4645ba5a90e8fff/docs/engineering/evidence/ccpbank/services.json). The current 8,704-byte CCP slot holds 8,694 linked bytes, a two-byte CRC and eight bytes of padding.

| Guest profile | Unassigned estimate | Largest current gap | Estimated balance after both savings and CCP | COM test bytes |
|---|---:|---:|---:|---:|
| cpmsim 63K plain | 14,797 | 7,168 | +11,597 | 64,512 |
| cpmsim 63K MMS | 14,798 | 7,168 | +11,598 | 64,512 |
| cpmsim 62K | 10,701 | 3,072 | +7,501 | 63,488 |
| RomWBW 63K plain | 7,629 | 2,304 | +4,429 | 64,512 |
| **RomWBW 63K MMS** | **5,838** | **2,304** | **+2,638** | **64,512** |
| RomWBW 62K, manual 6 | 10,701 | 3,072 | +7,501 | 63,488 |

All figures are bytes. The balance adds 1,792 and 3,712 to the unassigned estimate and subtracts 8,704. It includes fragmented space and unqualified gaps. **No current gap fits the CCP.** Establish a legal contiguous window or cost a split image and its relocation machinery. Start with RomWBW 63K MMS, then verify each other map independently.

On RomWBW 63K the services view maps pages [4, 7, 6, 7]. Page 7 aliases system memory. Protect the switcher, firmware and gateways at F400h–FFFFh and the enabled TCAP alias at 5600h–5CFFh. Count each physical byte once. On cpmsim distinguish the 9000h and 8000h splits.

## Experiments

1. **Repack services incrementally.** Compare the unchanged map, seven uniform 768-byte slots, temporary placement of the 29-record input buffer, and both changes together. For every candidate show live ownership through cold boot, package admission, verification, rollback, normal dispatch, interrupts and warm recovery. Identify where all 3,712 input bytes go. The stream may originate in a live transient. Do not overwrite caller memory or count relocated storage as a net saving. Retain the 1,851-byte rollback copy unless equivalent recovery is demonstrated.
2. **Move the real command loop.** Trace cold entry, prompt, lookup, CPX loading, command execution and automatic warm return under the default CCP. A Mini host is useful for bring-up. Require the default host for a pass. Trace PC, SP, bank selection, interrupt state, page zero, DMA, FCB and error returns. Exercise CCP → Bank 0 → Bank 2 service → CCP and CPX-initiated calls. Guard the suspended command stack and service context against reentry. Audit all absolute CCP references, hooks and loader bindings.
3. **Measure what Bank 0 actually gains.** The 1E00h–3FFFh window also stages cold images. Demonstrate a checked allocation there across installation, warm return and recovery. Deduct retained staging, relocated buffers, gates and workspace. Report gross and net bytes, largest safe run, remaining CCP growth room and switch latency. Distinguish a working move with zero gain from a useful release of space.
4. **Keep mutable-state work independent.** First qualify the existing [reconstruction path](2026-12-28-banked-cpx-runtime.md) without a state provider. Then repeat the [PR #117](https://github.com/CPMArchives/BetterCPM-Banked/pull/117) checks as a separate experiment. Its private RR_ENTRY and ROUTEX bindings assume the old caller mapping. Revalidate them before use. Check the 127-byte exchange, provider reload and nested ownership without requiring that experimental interface in production.

## Acceptance and deliverables

Run every row against a matched control. Record any blocked or failed test explicitly.

- Exercise the listed maximum COM and reject one additional 128-byte record. Check the last byte, guards, prompt and subsequent CPX dispatch through RET, JP 0, BDOS 0 and BIOS warm boot. Repeat the [monitor DMA regression](2026-12-28-banked-monitor-dma.md) and [offline replacement and recovery suite](2026-12-28-current-ccp.md).
- With RCP present, reproduce the existing additional CPX allocation boundaries of 12,544 bytes on cpmsim and 4,352 on RomWBW. Test duplicate and failed loads, initializer rollback, middle removal, GET and POKE, nested shells, SUBMIT/XSUB, ECP, associations, TCAP and console recovery.
- On separate cold boots admit seven compact, seven extended and a mixed set. Invoke each service and NDR. Reject an eighth optional admission. Verify held references, replacement rollback, stale gates, retirement until cold boot and interrupted loads. Repeat with SHELL and the optional state provider occupying two of the seven slots.
- Supply reproducible build commands, emulator and disk hashes, before/after maps, guest transcripts and a six-row verdict. Compare the current design, CCP-only sharing and the earlier dedicated-bank experiment. Recommend adoption, a platform-specific option, deferral or rejection. Identify any owner decision and show its measured trade-off.

Follow current AGENTS.md and EDR-0861. Record consequential choices as they arise, including failed approaches that change direction. Submit unnumbered candidates for central consolidation. The [scope decision](decisions/pending/2026-12-28-ccp-only-bank2-study.md) covers this investigation only.
