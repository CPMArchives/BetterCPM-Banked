# Hybrid ECP accounting across shell session changes

[Guest evidence](results.txt) · [Session accounting decision](../../decisions/pending/2026-12-26-ecp-session-credit.md) · [Frame encoding decision](../../decisions/pending/2026-12-26-ecp-session-frames.md)

This experiment combines the [session manager from PR #58](https://github.com/CPMArchives/BetterCPM-Banked/tree/4bad2c3ae59b0eaf64ad63e6c66f452da139e9dd/docs/engineering/evidence/2026-12-26-shell-session) with the [hybrid inputs and active Phase F MMS from PR #63](../2026-12-26-ecp-shell-mms/README.md). All runs use disposable emulator images. The cold guard remains in place.

## Results

All four unbound controls reproduced the stale allowance. All four corrected profiles passed both the full run and the separate high-byte boot.

| Emulator | Shell depth | Fixed MMS bytes | TPA bytes | Free MMS bytes before and after | Verified returns |
|---|---:|---:|---:|---:|---:|
| cpmsim | 3 | 512 | 64,512 | 122,240 | 15 |
| cpmsim | 4 | 512 | 64,512 | 122,240 | 20 |
| RC2014 RomWBW | 3 | 506 | 64,512 | 244,992 | 15 |
| RC2014 RomWBW | 4 | 506 | 64,512 | 244,992 | 20 |

The eight corrected boots account for 70 returns, 36 decoded MMS reports and 28 maximum COM runs. Twenty COM runs reached FCFFh at maximum shell depth. The MMS probe requested 102,401 bytes, charged 102,528 plus a 256-byte reservation and returned the free count to baseline. A fresh cpmsim build reproduced both depths, controls and high-byte tests with identical checked output. Totals exclude repeats, controls and preliminary runs.

## Why cancellation changes accounting

Run `JNEST;CANCEL;SUBMIT SPENT`. JNEST consumes one of four units and MENU publishes its request for FILES. The CCP saves the remaining three units and script level zero while typed commands run. CANCEL rejects an older session and a different admission, queues a callback, closes the actual session twice and verifies exactly one callback. SUBMIT SPENT spends units on submission, PING and JNEST. The replacement MENU has one unit left at script level one.

| Observation | Saved pair alone | Pair with admission and session |
|---|---|---|
| RUNMAX after admission | 82, two units left at level zero | 90, zero units left at level one |
| Next generated PING | 81, runs with one unit left | Refused before resolver entry |
| Final echo | Runs | Discarded |
| Every returning frame | One remaining unit | Zero remaining units |

The manager correctly closed the reservation in both cases. The stale allowance lived in the ECP hook. The correction records the service ordinal and 16-bit session alongside the parked context, rechecks during typed work and restores only on a match. A valid waiting shell must still survive two intervening ECHO commands with its own allowance. The additional service read uses private opcode 136. Session numbers and the service ordinal are scoped to this boot.

The separate `JNEST;TURN` boot closes session 1, reserves and closes sessions 2 through 256 using manager calls and opens 257 without another editor or typed-command check. A close for session 1 must fail. The replacement publishes PING immediately. Its marker must be 83, showing that the new producer retained its fresh allowance. Checking only the low byte would restore the old pair and yield 82. ENDID rejects the stale close again, closes 257 twice and permits unload. A fresh PING and maximum COM follow.

## Interrupted handoffs

The guest uses JP 0 at the specified boundaries. The driver issues a recovery command where needed. Recovery is cooperative. Ordinary shell publication also returns through warm boot, so that event alone cannot establish abandonment.

| Interruption | Required evidence |
|---|---|
| NEXT exits after reserving, with no frame | Unload fails. DROP closes twice. |
| PART exits after eight frame nibbles | Unload fails. HEAL rejects an old close, closes twice and checks zero line length and depth. |
| NOACK exits on return before reading the saved frame | The return occurs once. Unload fails. CUT closes twice and checks empty state. |
| GAPOUT pops its last frame and exits before close | Unload still fails. REPAIR closes twice and checks empty state. |
| CANCEL interrupts a published request | The original FILES never runs. The stored callback survives close. Only the successor chain reaches maximum depth. |

FIRST and LAST isolate callback and ordinary hold ownership. AGAIN rejects an old admission after reload. The unmarked XTST copy checks ordinary deferred operation. The normal chains cover direct entry, submitted work, exhaustion and two independent typed siblings. At each depth limit the client refuses another frame and generic deferred copy, rejects stale cleanup and checks callback delivery and replay while a full 125-character line remains live. The maximum COM and FPROBE then run sequentially. Each suspended client compares its entire stored record on return. The earlier hybrid regression suite follows unload, including mixed SUBMIT producers, cancellation and expansion limits.

## Memory and scope

| Property | Three levels | Four levels |
|---|---:|---:|
| Single large allocation | 768 bytes | 768 bytes |
| Carrier payload including padding, out of 436 bytes | 409 | 436 |
| Manager overlay | 131 bytes | 131 bytes |
| Private control entry in carrier | 0180h | 019Bh |
| Stored bytes per logical 36-byte frame | 36 | 35 |
| Command storage | 125 bytes | 110 bytes |

Three levels use the PR #58 manager binary verbatim. The four-level manager changes only the entry offset. Its writable page contains five header bytes, one spare byte, four records and packed printable text. The client encodes the final opaque byte into the high bits of the eight seven-bit basename characters. Generation checks decoding and the guest compares all 35 encoded bytes. The CCP strips high bits on return. Arbitrary eight-bit return names are outside the test. Both carriers require the earlier experimental use of the allocation tail while held.

The bound hook adds a 57-byte region at 11B5h–11EDh including three key bytes, immediately after the reader. The save path occupies 49 bytes at 07C2h and the restore path 25 bytes at 16E2h. The four-level copy routine needs two more bytes for masking. These are private Bank 0 placements. An initial 52-byte save path exceeded its 49-byte slot and was rejected before boot. Sharing the lookup restored the limit. Image comparisons cover the startup package, common component, MMS entry, fixed slot and RC warm-stub area.

Use three levels as the baseline. Four levels remain a stress configuration given the name restriction and full carrier. These tests do not establish automatic orphan detection, arbitrary instruction interruption, sequence exhaustion, simultaneous shell owners, production linker ownership, or hardware operation. The same-count legacy queue ambiguity from the earlier hybrid study remains. The separately evolving 1.3 shell implementation needs its own integration run.

## Reproduction

Use the completed hybrid base and ECP_PLATFORM from [the earlier run](../2026-12-26-ecp-shell-mms/README.md), plus the unmodified 2026-12-26-shell-session directory and its sibling 2026-12-26-shell-owner from PR #58. Run `bash run.sh "$base" "$session"` from this directory with assertions enabled. The wrapper prints a fresh work directory. Each full run has seven Phase F reports. Each sequence test has two. The verifier checks normalized manager hashes, reconstructs the overlays, checks the transcripts and saves results.txt. Control output retains the discriminating cancellation section. The high-byte section retains the replacement and cleanup sequence. The corrected full runs retain the cleaned console transcript.
