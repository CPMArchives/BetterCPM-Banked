# Banked 1.6 — Isolate the machine recovery prefix

**The shared warm checks now assemble without a command processor.** The build enforces their dependencies in both the direct and driver variants. The same 23 bytes run at the same addresses in each corresponding image. This step changes source ownership. It saves no memory or cycles and does not make the complete return path safe with a damaged shell.

The [warm study](2027-01-01-banked16-warm.md) found that a refused load can call retained CCP code for cancellation before resumption. Isolating machine checks makes that dependency visible on the session side. The owner authorized this source step with byte equality required. The development parent is 991c5d9a07334ae565a610728d9cd16f787be9c6.

## What the boundary permits

| Source | Responsibility |
|---|---|
| [warm-cancel.inc](../../src/banked/warm-cancel.inc) | Private abort adapter. Normalize IOBYTE, set the cancellation latch and restore gateway state before falling through. A normal warm entry bypasses it. |
| [warm-prefix.inc](../../src/banked/warm-prefix.inc) | AGAIN sets SP to 7400h and checks the BDOS stack sentinel, CHECKVIEW result and entry guard. Failures branch to existing recovery exits. Success falls through into WSETTLE. |
| [session-return.inc](../../src/banked/session-return.inc) | WSETTLE reads the abort latch, handles conditional ECP and SUBMIT cancellation, then association return, PDS warm work, selected drive reset and CLEAN. WHANDOFF loads the adapter SP and jumps to the shell export only after CLEAN returns. |
| [warm-return.inc](../../src/banked/warm-return.inc) | Guard diagnostics and shared CLEAN remain in place. Cold startup still uses CLEAN. |

The prefix imports UB_STACK, CHECKVIEW, ENTRYGUARD, FAIL, VIEWBAD and STACKBAD. In the driver build the replay routine at 0F84h clears 18ECh and returns the sentinel from UB_STACK. The direct form reads the sentinel itself. Neither needs a shell symbol, cancellation latch, command buffer, PDS directory or ECP record. The abort adapter still writes the pre-existing latch. The two entry paths remain distinct.

The adapter's WHANDSP names the command build's 4000h transfer value. WENTRY names its 1E03h export. The default shell installs its own 70B0h stack afterward. All labels and aliases fit the assembler's significant-name rules. No jump, call, trampoline or service record was added.

| Profile family | AGAIN | WSETTLE | WHANDOFF | CLEAN |
|---|---|---|---|---|
| cpmsim | 4CBDh | 4CD4h | 4CF6h | 4D2Bh |
| RomWBW | 4CBBh | 4CD2h | 4CF4h | 4D29h |

These internal addresses describe the tested compositions. They are not new public entry points. The nine console veneers and five launch veneers remain unchanged.

## Enforcement and evidence

The [build check](../../tools/check_console_owners.py) checks the wrapper order, the two permitted forms of the nine instructions, the staged replay binding and prologue, the recovery import sets and the edges of session settlement. New numeric operands, aliases, includes, indirect transfers and extra declared imports in the prefix fail the check. A deliberate instruction change will require reviewing that rule. The checks constrain this source boundary and do not establish the behavior of arbitrary linked callees.

The [comparison tool](../../tools/audit16/prefix/check.py) assembles the prefix in isolation with machine bindings only. For each staged profile the output must match the complete interval from AGAIN to WSETTLE in the driver image. The direct variant must differ only in the three-byte sentinel access. The comparison checks the driver's actual eight-byte replay entry including the BDOS stack address. It also checks the full image inventories, TPA, admission count and fixed MMS limit.

[Comparison results](evidence/ccp16-prefix/comparison.json) · [Reproduction](../../tools/audit16/prefix/README.md) · [Decision candidate](decisions/pending/2027-01-01-banked16-prefix.md)

The two controls cover cpmsim and RomWBW in plain 63K, MMS 63K, MMS with TCAP 63K and 62K fallback. The primary branch retains the released 1.5 overlap as a comparison control. **Do not distribute its images as corrected media.** Only a disposable tree received the four maintenance inputs from 15025239a52890595104f8063cd0a9e5e1f5dda0, with the existing input staging locator redirected to application-input.inc. EDR-1173 remains separate. The earlier superseded maintenance candidate was excluded.

| Verification | Result |
|---|---|
| Direct byte comparison with the prior separated 1.5 build and matching release manifest | 20/20 images identical |
| Direct byte comparison with the corrected warm-study build and matching maintenance manifest | 20/20 images identical |
| Staged owner checks, isolated prefix assembly and compiled driver prologue | 16/16 profile builds passed |
| Recorded symbol tables, component, memory, RSX, session, shell, split, common and entry-guard metadata | 16/16 paired results identical |
| Owner tests including forbidden imports, hidden operands, replay substitution and premature handoff | 12 passed |
| Fresh emulator observations on corrected comparison media | 40/40 cases reproduced the prior PC/SP records and returned to the prompt |

The fresh runs used temporary driver images. Four legal exits per profile exercised RET, JP 0, Function 0 and direct BIOS warm. The eight oversized programs were refused with the expected diagnostic. All three output files matched the [warm study evidence](evidence/ccp16-warm/layout.json) byte for byte, so the traces are stored once. The final build with additional source checks produced the same media as the run. These observations cover selected execution boundaries, not every memory access or failure mode.

## Architectural limit and next experiment

The prefix still assumes a valid machine entry. The full platform route restores mapping, resident services and installed MMS state earlier. CHECKVIEW returns success without inspecting the directory in these profiles. The earlier directory validation remains essential. Guard success does not validate a shell.

Two concrete dependencies still prevent safe recovery from a missing CCP. Load refusal reads shell message data, and cancellation calls 1E06h before association restoration. Suppressing that call could leave an active SUBMIT queue live. Moving it after PDS warm processing could lose the abort condition. The next experiment should establish the smallest session-owned cancellation operation that can settle a known active queue with the shell absent. Test inactive, active, failed and interrupted deletion, caller location, association ordering and diagnostic fallback. Require a known outcome or a controlled stop before acquiring input. Retain the replacement contract and avoid duplicating the file service or inventing a general recovery protocol.

The three logical banks, FD00h/F900h application boundaries, seven RSX admissions, fixed MMS ceiling of 512 bytes, storage and firmware ownership, interrupt policy and current capabilities remain unchanged. No reader retirement or physical relocation is included. Hardware behavior, service latency, damaged-shell recovery, active or interrupted cleanup and independent qualification remain outside this source change. Merger and release publication remain on hold.
