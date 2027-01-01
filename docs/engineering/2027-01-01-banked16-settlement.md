# Banked 1.6 — SUBMIT cancellation and refusal diagnostics without a surviving CCP

**Give the session the outcome of the last queue operation, not just an “active” flag.** On cpmsim and RomWBW, a disposable routine printed both existing refusal messages and cancelled an unread SUBMIT tail after the Bank 0 shell had been removed. It could also leave an already exhausted stream alone when given the reader's earlier decision. That distinction is missing from the current cancellation interface.

This extends the [isolated machine prefix](2027-01-01-banked16-prefix.md) at 031ef732bf6476eb73d6e5a71ce1cb31de8c9907. It is an owner-authorized study. No product code, release media, public interface or placement has changed. Merger and publication remain on hold.

## What must survive

| Dependency today | Proposed responsibility |
|---|---|
| [REFUSED](../../src/banked/session-load-error.inc) chooses shell strings at 1E0Dh and 1E23h | Keep the existing reason, text and ordering in a session adapter that survives loss of the shell. Leave loader size, source and readback checks in execution. |
| [WSETTLE](../../src/banked/session-return.inc) calls 1E06h after clearing ECP on cancellation | Call one session operation at the same point. A successful cancellation returns to settlement. An uncertain mutation prevents new work. |
| CS_PREP, CS_A0CALL, CS_USER and CS_CANCEL are in the shell | The session must know the exact A0 queue name, whether an unread tail is owned, and the user to restore. The kernel already supplies file and user services. |
| WHANDOFF sets SP and jumps to 1E03h | Require a separately trusted shell entry before transfer. Otherwise use a known independent recovery route or controlled stop. Finishing cleanup cannot certify the next shell. |

Preserve the distinction between rejection and full warm entry. [Launch](../../src/banked/launch.mac) supplies F on a failed read. [System](../../src/banked/system.mac) supplies O for oversize and B for a bad copy. The existing selector prints FILE WILL NOT FIT for O and READ ERROR otherwise. The trial exercised O and F. B was reviewed in source only. An initial empty-file test produced EMPTY PROGRAM in the command parser before CVREJECT. It was excluded from the read-error count. The measured read test instead forced a failed Function 20 result after the prompt.

## The reader knows something cancellation cannot reconstruct

In the assembled command source, CS_DATA decrements the queue record count. CS_FILE requests Function 16 to close a shortened queue or Function 19 to remove the consumed final record. After either succeeds, the reader publishes 1 at 004Ah. The tested command still came from SUBMIT in both cases. The file no longer exists in the second case.

The current CS_CANCEL tests that byte, rebuilds the FCB, calls Function 19 through CS_A0CALL and clears activity without checking the result. Both control cases attempted deletion. In [UB_DELETE](../../src/bdos/unified.mac), no matching entry, a failed flush and a failed allocation rebuild can all lead to UB_BAD and FFh. Checking for FFh alone cannot distinguish normal exhaustion from uncertain mutation. A directory lookup by name also cannot prove that a later file is the one this command owned.

The test therefore modeled the reader publishing a distinct exhausted value on the successful final-delete path. It deliberately did this **before** deleting the shell, without inferring anything from the later directory. It worked for the simple submitted refusal. A real producer and all its consumers still need implementation and qualification.

## Experiment and results

[Reproduction and field definitions](../../tools/audit16/settlement/README.md) · [Guest fixture](../../tools/audit16/settlement/trial.mac) · [cpmsim](evidence/ccp16-settlement/cpmsim.jsonl) · [RomWBW](evidence/ccp16-settlement/romwbw.jsonl)

The 28 observations comprise 11 paired cases on each base 63K platform and six additional cpmsim cases. Four controls retained the shell. In the other 24 cases the host filled 1E00h–3FFFh with HALT at CVREJECT, redirected the two operands and cancellation call, and rejected instruction fetches from that Bank 0 span. The disk and terminal checks ran on fresh copies of the corrected 1.5.1 comparison images, pinned by hash to the preceding study. The separate maintenance source was 15025239a52890595104f8063cd0a9e5e1f5dda0. No maintenance edits or repair adoption are part of this work.

| Case on both platforms | Observed result after refusal |
|---|---|
| Shell present, unread tail or final record | Each called 1E06h and attempted one deletion. Both reached handoff. |
| Direct oversize and forced read failure | Correct wording, zero queue deletes, association stub, PDS and DMA reset reached. |
| Submitted oversize with unread tail | One successful deletion at A0. The queue was absent afterward. |
| Last record with original flag | A second delete returned FFh. The conservative trial stopped despite a legitimately empty queue. |
| Last record with modeled exhausted tag | No delete. Activity cleared and the path reached handoff. |
| User 7 at cancellation entry | The delete ran as user 0 and returned to user 7. |
| Simulated FFh instead of issuing the delete | The queue remained. The abort latch stayed set. No handoff. |
| Re-entry immediately before or after delete | Two prefix visits, no repeated mutation. The queue remained before and was gone after. Both stopped with the same pending value. |

Ten shell-absent cases reached the instruction immediately before the handoff stack change. Fourteen stopped earlier, including diagnostic counterexamples. All 24 left the filled region unchanged at the endpoint. This checks execution and final contents, not every memory read. The observer parked the guest before transfer. **No shell reconstruction or usable prompt was demonstrated.** Nine altered evidence sets were rejected by the checker.

### The user context is a separate obligation

On cpmsim a simulated delete failure returned normally through the wrapper and restored user 7. Re-entering on either side of the delete abandoned that wrapper and left user 0 selected. Merely preventing a second delete is insufficient.

The second fixture saved the user before publishing a pending marker. On re-entry it marked restoration attempted before calling Function 32 once. Both interruption sites then ended at user 7 with no extra delete. Interrupting restoration itself left user 0 and reached the stop on the third prefix visit. That case demonstrates bounded failure, not successful restoration. These tests set the private user byte to 7 at refusal. They do not test a full PATH lookup, borrowed drive restoration or a real device fault.

## Proposed minimal contract

1. **Publish the disposition at acquisition.** Distinguish no submitted command, a submitted command with a known tail, and a submitted command whose last record was deleted. Preserve submitted-source semantics for both active cases. The trial used 0, 1 and 2. No encoding is reserved by this study.
2. **Settle once on the private stack.** An inactive or verified exhausted stream needs no deletion. For a known tail, save the immediate user before borrowing user 0, arm ownership before mutation, use the explicit A0 FCB and restore the user on return. Do not clear the obligation on an unexplained failure. The trial uses 80h and 81h to distinguish pending and restoration attempted. They do not prove what reached media.
3. **Keep the order.** Preserve the existing ECP cancellation, queue settlement, association restoration, PDS handling, drive reset, CLEAN and handoff sequence. On interrupted work, restore only established safe context and stop if the filesystem outcome is unknown. Never silently read the remaining stream. The trial stops before the association stub on uncertainty. A live association needs its own demonstrated unwind before this can become product policy.
4. **Separate the next shell from the old command.** Retain the published replacement entries, including processors with a no-op cancellation adapter. Do not apply default SUBMIT semantics to a replacement's private state. Keep the current CCP header and offsets until compatibility is established. Move the two diagnostic inputs out of the disposable shell's lifetime without inventing a new error protocol. An unsafe machine still needs independent diagnostics, not a Function 9 call through suspect services.

## What the trial does not buy

The trial occupies 140 bytes, or 161 bytes with one bounded user restoration attempt. Both totals include 37 bytes of text, an FCB template and a saved byte. They exclude the producer, failure reporting, shell validation and production integration. The observer lent it the abandoned 199Fh–1A55h loader interval for one return only. That destroys part of the next loader. **This is not a placement proposal.** The console has only five nominal spare bytes in the limiting profile. The apparent 204 bytes following the worker are occupied by queue-key handling, drive query and the full-buffer helper. Do not budget either as room for the service.

No general transaction journal, extra callback registry, task state, bank, RSX slot, TPA allocation, firmware change or storage reassignment is justified. Retain the three logical banks, FD00h/F900h limits, seven RSX admissions, fixed MMS ceiling of 512 bytes, entry and interrupt contracts, and existing timing budgets. Keep nested shells, ECP, associations, SUBMIT/XSUB, history, stacks, CPX lifecycle, drivers, TCAP and replacement support. Reader retirement is separate.

## Next step

**Prototype the actual queue producer and a single session cancellation entry together.** Begin with the existing shared reader helpers rather than shipping the duplicate fixture. Audit every writer and zero/nonzero reader of 004Ah, especially [acquisition and ECP source sync](../../src/banked/ecp-context.mac), [cold startup](../../src/banked/ccp.mac), echo-key cancellation, parser errors and the cooperating transient failure latch. Cold startup deliberately synthesizes activity to discard an old queue. It is not a successful submitted read. Do not reinterpret it as proof of ownership.

Before freezing layout, exercise a replacement queue created after final consumption, an active tail replaced by a command, associated S staging and publication, user/drive restoration after lookup, XSUB and nested returns. Define which owner may cancel a newly created queue. Test both genuine storage errors and nonlocal exits during each mutation. A new shell must be checked independently, with a diagnostic stop if it cannot be trusted. Require an actual subsequent legal load on both platforms and all eight profiles before accepting placement. The present results exclude live association cleanup, the 62K selector, installed-hook combinations, hardware timing, physical media fault injection and independent assurance.

[Decision candidate](decisions/pending/2027-01-01-banked16-settlement.md)
