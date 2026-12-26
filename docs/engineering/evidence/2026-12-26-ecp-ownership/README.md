# Which command owns the allowance?

[Guest consoles and checks](results.txt) · [Decision candidate](../../decisions/pending/2026-12-26-ecp-ownership.md) · [Parent fixture](https://github.com/CPMArchives/BetterCPM-Banked/tree/983ac90b8f525ae33853a9f7641d9e5fa7ab9211/docs/engineering/evidence/2026-12-26-ecp-context)

The 63K comparison uses the earlier four-unit allowance and two-level script limit to expose boundary behaviour. Neither value is a proposed default. Both versions charge eligible ECP fallback attempts. The explicit version also charges a cooperating SUBMIT after queue close, before final success. The observer uses the original disk SUBMIT and charges a new queue when its nonzero record count differs from the number expected. It checks before reading, and routes refusal through the CCP's existing queue deletion path. The observer cannot undo the writer's replacement of an older queue.

| Input | Explicit | Observer |
|---|---|---|
| Five typed PINGs on one line | All five run | All five run |
| SUBMIT TWO then pending PING | Submitted PINGs share units, typed sibling gets fresh units | Same |
| ALPHA through two generated scripts | Third resolver refused | Same |
| FLOOD creates a script with five PINGs | Two PINGs run before refusal | Same |
| LEGACY MANY | Four PINGs run | Three PINGs run after one unit for the launch |
| LEGACY L1 to L2 to L3 | L3 runs | L3 refused |
| SUBMIT R1 to R2 to R3 | R3 refused | Third script runs at apparent level one |
| Private context component including state | 179 of 192 bytes | 189 of 192 bytes |
| Context state | 3 bytes | 4 bytes |
| SUBMIT growth against source control | 52 bytes | 0 bytes |

Both variants use a 218-byte acquisition hook, up seven bytes from the parent. The observer shares one short diagnostic between depth and budget refusal to fit. Its initial 203-byte version exceeded the available space. The explicit build retains separate diagnostics. The disk's unmodified SUBMIT also runs under LEGACY in each guest.

## Evidence of command origin

In this fixture the editor seeds the pending command list before expansion, and only that list is re-split. The first attempted hook at the worker jump was ineffective because reconstruction relocates the CCP call to its own runtime. The five-command control still reported 03, 42, 41, 40 and refusal. The corrected hook tests carry after the relocated call returns. Success resets source, level and allowance for the next pending sibling. A miss proceeds to XONE or the editor. Batch records and resolver replies do not take the sibling path. The hook assumes that only typed text seeds this list. A future producer of generated pending text will require explicit origin tracking.

The resolver prints two hex digits before its input. From high to low, two bits identify editor, pending, shell or batch, two encode level, and four encode remaining units. Five independent commands therefore report 03 then four occurrences of 43. D2 identifies batch level one with two units left. The extra 43 in each transcript follows SUBMIT TWO.

## Why the observer misses a launch

R1 contains SUBMIT R2 and two old records. R2 contains SUBMIT R3 and one old record. R3 contains PING. Each SUBMIT deletes the previous queue and creates a new one. The CCP observes counts of 3, 2 and 1, exactly as if it had consumed three records in a single script. The final D2 shows that two launches went uncharged. No old record should execute. In the separate LEGACY test, each queue has one record and the next expected count is zero. The observer detects each replacement there.

## What the count can establish

Between resets let L be remaining units and E the expected count. In the observer model, 255 × L + E decreases for every accepted nonempty record and fallback attempt. A match decreases E by one. A mismatch costs one unit and leaves at most 254 expected. A fallback costs one unit. From four units and zero expected, this gives a deliberately loose bound of 1,020 such events combined. The [model check](bound.py) ranges over all byte counts, including values beyond ordinary SUBMIT output, and ignores the additional depth restriction. It models no resets, counter corruption, independent task transitions or non-returning programs. This is a bound on counted events, with no guarantee of exact script depth or elapsed time.

## Reproduction and scope

Use the linked parent revision's instructions through both policy variants, preserving ECP_PLATFORM. From this directory invoke bash run.sh with the absolute path to the completed parent lab's both directory. The script prints the new lab path. It runs the explicit and observer campaigns concurrently. Each uses fresh images, the same stock SUBMIT for LEGACY and a separate cancellation audit disk. The transcript strips editor redraws. Verification compares common component metadata, maps and normalized cancellation and expansion output with the parent. Each profile exercises two maximum COM runs, four live shell frames and a 127-byte replacement.

The parent system is the pinned 1.1 research fixture based on 484e9f8f. CCP, MCL worker and SUBMIT sources at that base compare unchanged with 4dec2c0a before fixture edits. The later MMS deployment, physical hardware, associations, task switching and combined explicit plus observer behaviour were outside this comparison. The selector and addresses remain private.

## Cancellation on refusal

[Separate before and after transcript](cancellation.txt) · [Decision candidate](../../decisions/pending/2026-12-26-ecp-refusal.md)

The [MCL proposal](../../1.3-MCL-SEMANTICS-PROPOSAL.md#submitxsub-ordering) distinguishes successful exhaustion from a recognized error. In both comparison images a fallback refusal in SUBMIT MANY discarded the pending ECHO SIBLING via CCP_LREPORT. In contrast, explicit R3 refusal went through SU_ERROR and a normal warm return. Observer L3 refusal went through CS_DROP. Both permitted ECHO AFTER to run. These are experimental behaviours.

The follow-up uses new images. The cooperating client preserves the refusal code while calling the existing private function 245 with DE=4253h during active submission. Its size increases from 3,989 to 3,999 bytes. The observer adds a 14-byte wrapper to the reclaimable CCP workspace. It routes refusal with a nonzero count to CS_ERROR at 1FB8h, leaving true exhaustion alone. The wrapper checks the pinned call and destination bytes before installation. Both tests require fresh PING after each refusal, successful SUBMIT TWO with pending PING, and a maximum COM run. These targeted tests supplement the main comparison. They do not repeat the entire suite on the follow-up images.
