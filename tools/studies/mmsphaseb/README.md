# Phase B · Combined MMS 1.0 study

26 December 2026 · BetterCP/M Banked 1.1 · cpmsim and RCZ80_std RomWBW emulation

**Disposition.** The combined Z80 study passes the paired functional campaign. Advance to independent qualification on this baseline. The [approved Q10 contract](../../../specifications/MMS-Q10-INTERFACE.md) remains the target. The review labels in that document describe its original issue. See the [approval record](../../../docs/engineering/decisions/pending/2026-12-26-mms-q10-approved.md).

## Measurements

| Isolated image | cpmsim | RomWBW |
|---|---:|---:|
| Fixed MMS bytes | 512 | 492 + 7 pre-save + 7 scratch = 506 |
| Remaining fixed bytes | 0 | 6 |
| TPA, bytes through FCFFh | 64,512 | 64,512 |
| Switcher region, bytes | 768 | 768 |
| Linked service tail, bytes | 1,237 | 1,268 |
| Pinned pool charge, bytes | 8,576 | 8,576 |
| Initial pool metadata, bytes | 8,192 | 8,192 |
| Initial free in 8 MiB fixture, bytes | 8,371,840 | 8,371,840 |
| Transient installer, bytes | 7,145 | 6,978 |

The common switcher, existing OS support, banked service storage and transient installer are separate from the fixed slice. Both images reserve (57 + 10) × 128 bytes. The last ten units cover the measured tail, including the decoder, private owner operations and their data. Relative to the previous 7,552-byte pinned example the incremental charge is 1,024 bytes. XSUB retains its 510-byte isolated placement at 0C00h. The fixture presents a synthetic 8 MiB pool. These results say nothing about the amount of physical RAM installed on a particular machine.

## Evidence and scope

[Checked results and hashes](results.txt) · [Z80 client](client.mac) · [banked additions](extra.mac) · [study builder](build.py)

The same assembled service image handles ordinary BDOS 190 and direct mapped release. No-slot refusal precedes installation. The assembly example extracted from the specification runs without a launcher, sees unavailability before installation and prints 007FBE80h afterward. The Python report independently derives the expected count from each linked tail. The high test client runs three times per emulator, before TICK, with TICK and after unload. BIG verifies the TPA twice per emulator.

* The client exercises every service, both INFO forms, the final legal four-byte request at FCFCh, overlapping and overlong reports, ordinary and held charges, equal and growing RESIZE, overlapping COPY, low-buffer I/O, mapping, malformed release and retry.
* The owner selector lives in the service bank. A write to the old B820h fixture does not change ownership. The client simulates a trusted launch, issues a recipient grant, transfers, checks both handles from the sender, clears sender objects, switches owners, verifies the recipient, frees, retires and reuses its slot, and verifies revocation. The private test driver selects contexts directly. The production shell and warm-boot lifecycle are outside this study.
* The client checks status 00h and representative failures 01h through 0Dh. It forces busy, latched fault and exhausted serial state in a disposable image and temporarily redirects one payload read to a carry return. These are controlled injections. They establish the observed return behavior only. The fixture restores the serial state after refusing issuance. There is no public reset operation.
* Both IFF states are sampled around INFO. MAP entered enabled returns masked and successful UNMAP restores the saved state. The previous page-specific trigger is gone. RomWBW permits early activation for eligible headers below FCh and uses the banked path on page FCh. The forced busy test caught an invalid direct return from the system view. The revised code uses the system exit before returning BUSY. A cpmsim prototype at FFCFh tripped the entry stack guard and was discarded. A positive request rounding to 65,536 units initially returned RANGE. The final image returns SPACE for the tested 7FFFFFh request and preserves the result sentinel.

## Reproduction

Use the prepared [paired interrupt study](../mmsirqroutes) lab with its z80asm, simulator builds, baseline media and exported REPO, LAB, SAFE, KIT, AS, STD and tool paths. The lab assets are external prerequisites. Run from tools/studies with a fresh prefix and default study settings.

```sh
bash mmsphaseb/run.sh phaseb01
python3 mmsphaseb/report.py phaseb01
```

The builder derives disposable sources from the prior campaign, applies the Phase B edits before assembly and uses temporary media. The inherited helper clients are built as dependencies. Only the commands selected by this campaign count as tested. Compare the service and client hashes and observed outputs. Terminal log hashes identify this run and may change with timing.

## Phase C gates

Repeat with independent oracles for all fields, high counts, boundary spans, every status path and side effects, full serial and grant limits, interrupted accounting, stack high-water marks, interrupt latency and queue integrity. Validate the cpmsim FE8Dh–FE8Fh return sequence against every mailbox user, including disk activity. Recheck RomWBW system dispatch, COLD, low continuations and interrupted or abandoned mappings. Verify actual nested refusal and late metadata faults under load. A forced busy byte does not demonstrate nested entry. The old 205 T handoff has not been remeasured here. Qualify production lifecycle hooks, tools and target hardware before claiming release readiness. No production sources, ROM, release disks or public bindings were changed.
