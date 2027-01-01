# Banked 1.6 SUBMIT producer and session cancellation prototype

**The default reader can hand the session a precise cancellation obligation.** A real submitted command with an unread tail incurred one session delete on refusal. A final command incurred none. Both ran a subsequent program. The [previous experiment](2027-01-01-banked16-settlement.md) had to supply the distinction from the emulator. Here the guest produces and consumes it.

This opt-in experiment extends 32fba3aeedd428297668e48f01ff0ad0e777446c. [Decision candidate](decisions/pending/2027-01-01-banked16-submit-session.md) · [Reproduction](../../tools/audit16/submit/README.md) · [Links and hashes](evidence/ccp16-submit/links.jsonl) · [Console tests](evidence/ccp16-submit/stock.jsonl) · [Observed intervals](evidence/ccp16-submit/cpmsim.jsonl)

## Where ownership changes

The [reader](../../tools/audit16/submit/reader.mac) retains the real CS_DATA choice, A0 wrapper and command data. The original function number survives the call on the stack. Only a successful directory status publishes that number at 004Ah, before DMA reset and echo. The first attempt stopped at startup because a valid close returned 3. Accepting directory slots 0 through 3 corrected that error. An uncertain result goes straight to a stop without the former error-path delete.

| Byte at 004Ah, hexadecimal | Meaning and action |
|---|---|
| 00 | No submitted command to cancel |
| 10 | Function 16 closed the shortened file. Delete once if ECP continuity remains. |
| 13 | Function 19 already removed the last record. Clear activity without another delete. |
| 80–9F | A cancellation attempt owns the low five bits of saved user state. Re-entry restores once and stops. |
| C0–DF | Restoration attempted. Re-entry stops. |

Both successful tags remain nonzero for ECP and the existing F5h notice. Acquisition still resets activity. The [session](../../tools/audit16/submit/session.mac) builds the exact A0 FCB at 496Dh from the resident queue name at 05DDh, zeroes the remaining 24 bytes and uses private BDOS at 6000h. It reads the current user at 6CEFh, marks the attempt before selecting user zero and restores via Function 32. This is the immediate context, separate from the shell's caller snapshot. An unexpected tag or nonzero session delete result stops. The earlier producer and this private delete have different status checks.

Direct cancellation callers and the echo-key path enter the same service. Cold retirement calls the original cleanup body without fabricating an active command. Malformed input still follows the earlier reader policy. The existing ECP watcher clears 48FBh on observed queue replacement. Zero relinquishes the tail claim. This does not prove identity across unobserved mutations, deleted files, prepaid admissions or every XSUB path.

## Placement is provisional

The [linker](../../tools/audit16/submit/build.py) requires pinned complete images. Only the default 8,704-byte BCP1 slot changes, including its recomputed CRC. The [installer](../../tools/audit16/submit/install.mac) shares the former FCB builder space. It runs after startup transfers to 1E00h and before the existing cold B2 loader. It copies 137 bytes from 3F30h–3FB8h, past the cold FCB and below V_HEAD. This seed is disposable when command workspace becomes live.

The runtime span is 4C1Bh–4CA3h, ending exactly at the RomWBW cancellation entry. It replaces already executed startup and banner bytes. Direct re-entry there stops. After copying, the installer changes the settlement call and two diagnostic addresses. The 23-byte recovery prefix and handoff remain intact. The session no longer needs the original strings or shell vector at refusal. The loaded default package still supplies the initial seed, so this placement cannot establish an independent trust boundary for replacement processors.

The [prefix comparison](evidence/ccp16-prefix/comparison.json) and both sets of 20 parent hashes matched. Linking leaves three logical banks, FD00h and F900h TPA limits, seven RSX admissions, the 512-byte MMS fixed ceiling, firmware and storage owners, BIOS and BDOS entries, application input, loader checks and stack reservations unchanged. No extra task, callback, storage format or public ABI was introduced. Installation, stack high-water marks, interrupt latency and device timing need separate qualification.

## What ran

Only private derivatives of the corrected comparison at 15025239a52890595104f8063cd0a9e5e1f5dda0 were booted. The development lineage still has the separate 1.5 input defect. No maintenance source was imported or edited. Neither ordinary build nor replacement allowlist changed.

All 25 ordinary boots reached a subsequent legal program and prompt. Each profile exercised an oversize program directly and through SUBMIT with an unread tail or final record, plus signalled failure with and without replacement. They cover base 62K and 63K, plain and TCAP on cpmsim and base 63K on RomWBW. The additional 13 base 63K cpmsim observations distinguish the following outcomes.

| Probe | Result |
|---|---|
| Oversize tail, final, direct | One, zero and zero session deletes respectively. All reached association return, PDS, DMA cleanup and another program. |
| F5h failure with original or replaced queue | The original tail was retired. A newly created same-name queue was spared and its KEPT command appeared. |
| Forced read error | READ ERROR, one tail deletion and another program. |
| Shell filled with HALT at refusal | Correct diagnostic and cancellation, no instruction fetch from the filled span and unchanged final contents. The observer parked before transfer. |
| FFh substituted after real close or final deletion | No publication or second mutation. The queue remained only after close. |
| FFh substituted for cancellation, or re-entry before or after deletion | User 7 restored, no repeated delete, no handoff. Disk state differed across the interruption boundary. |
| Re-entry during restoration | Stopped with user 0 still selected and C7h retained. No retry or new work. |

The cpmsim source was recovered from the prior build cache and matched its input inventory. The ROM matched the [Phase A hash](2026-12-31-banked16-audit.md). Offloaded RC2014 build inputs prevented rebuilding its observer. Ordinary RomWBW runs used the local rc2014-usb executable with SHA-256 847abac8ffd1a2c0c5d1c7f436347591256c6f76d5d4e459eb940f5037a2a21e. Only cpmsim supplies internal counts. The fixtures do not model arbitrary interruptions inside BDOS or prove absence of every shell data read.

## Next boundary

Exercise a nonlocal exit **inside the producer's borrowed-user interval**, including the interval between file completion and publication. The reader still uses the shell's CS_USER there. First establish which exits can actually bypass restoration and acquisition, then decide whether one session-owned file operation should cover that interval too. Keep the stop on uncertainty until a trusted recovery path exists. A fresh shell after destruction, replacement compatibility, full XSUB, nested input, association, echo-key, cold reload and hardware campaigns remain open. No merger, release or risk acceptance follows.
