# A single ECP resolver alongside nested shells and the file adapter

26 December 2026 · BetterCP/M Banked 1.1 · Isolated emulator trials

[Standard profile transcripts](results.txt) · [Expanded MMS results](mms-results.txt) · [Accepted direction](../../decisions/pending/2026-12-26-ecp-direction.md) · [Experimental layout](../../decisions/pending/2026-12-26-ecp-coexistence.md)

## What runs

MENU launches FILES, then VIEW, then TOOLS. With four live frames, the packed XONE service publishes a 125-character line beginning with RUNMAX and a pending mixed-case ECHO. Ordinary search misses RUNMAX. A0:ECP.COM publishes BIG and exits. The CCP runs the full-size program before the echo. Each parent verifies its 36 saved bytes as it returns. No host input is required between MENU and the prompt.

The second chain starts from a SUBMIT file, with an older RUNMAX pending. The observed order is MENU save, BATCHDONE, the older RUNMAX and BIG, FILES, VIEW, TOOLS, the new RUNMAX and BIG, the echo and four returns. ECP is a continuation within a command. The shell uses the separate acquisition path after the existing queues. This preserves the two different lifetimes.

## Layout

| Bank 0 range, inclusive | Bytes | Owner |
|---|---:|---|
| 1D00–1DFF | 256 | CCP length fields and two 127-byte buffers |
| 3CF7–3DC3 | 205 | XONE acquisition hook inside the vacated CCP block |
| 496D–4990 | 36 | Existing loader FCB |
| 4991–4A34 | 164 | ECP core including two state bytes |
| 4A35–4A37 | 3 | Unassigned |
| 4A38–4AFE | 199 | File adapter FCB, DMA and overlap tail |
| 4AFF | 1 | Unassigned |
| 4B00–4B7F | 128 | Existing loader DMA |
| 4B80–4BEF | 112 | Full-tail guard and response routine |
| 4BF0–4BFF | 16 | Unassigned |

The trial moves the five-byte tail guard to 4B80h. A direct call removes a three-byte jump. The reply starts at 4B85h. With five additional private dispatcher bytes and one CCP byte, ECP costs 282 linked bytes. The adapter shrinks by 199 bytes where it was originally linked and reserves the same amount elsewhere. The shell line area consumes an additional 256-byte reservation, releasing 256 bytes inside the existing CCP carrier for its hook. The packed shell occupies one 768-byte Bank 2 allocation and uses the experimental manager overlay from PR 32. The one-byte CCP growth shifts the original shell hook origin by one. The assembler resolves both ECP routines and the CCP against the relocated buffers. No operand scan is needed.

The [earlier live audit](../../2.0-BANK-0-AUDIT.md) established observed loader use. The builder checks the new intervals. The XONE hook and manager use the pinned shell study's guarded disk edits and CRC updates after linking. No stock alternate CCP or dual-selector image is assumed. Component hashes compare the released-profile builder output before those edits. Compare the raw guest hashes separately. The shared component and memory map match the unmodified control on each base profile. The expanded MMS fixture also uses a switcher stub inside the existing allocation, so the byte identity comparison applies only to the base profiles.

## Scope and tests

The main harness also exercises the earlier ECP negative cases, caller state and DMA, cold restart, the A1 decoy, full input and reply lengths and queue cancellation. A second run checks Ctrl-K, variable expansion and the sixteen-slice RomWBW positive search case. A third loads XONE and runs the earlier Function 33 overlap test, followed by ECP to BIG. The sweep covers offsets −36 through +128 relative to DMA. It checks return codes and two outer sentinels. It does not compare all returned data.

Across the four base profiles the 12 sessions completed 28 maximum-size program runs, eight four-level chains, 32 frame comparisons and 660 random reads. The 1D00h CCP buffers live in Bank 0. MMS uses the same numeric offsets for scratch in a different bank.

The expanded 63K workload derives from MMS revision 17234436. It retains the 512-byte fixed limit, the 0400h–1FFFh storage-bank study reservation and the 510-byte XSUB move to 0C00h. It uses hypothetical expansion ports and the experimental 8 MiB payload. The stock firmware ROM is unchanged. This does not establish availability of the expanded pool on retail hardware. The XSUB move excludes simultaneous optional FDF at that address.

Each MMS cycle installs the service, enables ECP, loads XONE, runs ASK through SUBMIT and XSUB, executes the four-deep ECP chain, runs the mixed service workload and controlled exits, checks reporting, resolves another BIG, runs the instrumented page tests, repeats ASK, unloads XONE and checks VER. COLD separates cycles. The inherited checker validates the trace and interrupt events. A preliminary uninstrumented attempt skipped Q5CHECK and produced MMS FAIL at MMSPAGES on both machines. The corrected sequence restores the preceding metadata cleanup and the required serial and timer fixture together. The preliminary failure cannot isolate either cause by itself.

Both expanded 63K emulators passed two cold-separated cycles each with the 15-service MMS image, four shell frames, ECP, relocated file workspace and XSUB. The original single-workload trace and event checker passed on both. These runs add eight maximum COM executions and sixteen verified frames. The separate 19-case MAXALLOC regression was outside this run.

The trial proves compatibility only for the tested acquisition and warm-return paths. Explicit extensions and file associations remain a separate study. No new contract for cancellation in the middle of a reply, authorization, shell relocation, combined FDF ownership or repeated alias expansion follows from these results.

## Reproduction

Use a complete checkout with the pinned commits from [PR 27](https://github.com/CPMArchives/BetterCPM-Banked/pull/27), [PR 32](https://github.com/CPMArchives/BetterCPM-Banked/pull/32) and [the MMS study](https://github.com/CPMArchives/BetterCPM-Banked/tree/1723443666e5771a2b99ebef84ca3bea49115197/tools/studies). Set ECP_PLATFORM as in the [parent study](../2026-12-26-ecp-loader-gap/README.md). Invoke bash docs/engineering/evidence/2026-12-26-ecp-coexistence/reproduce.sh from the repository root. Use Python 3 with assertions enabled, Git, cpmtools and Udo Munk z80asm 2.1.

For the expanded workload set MMS_BIN to the absolute directory containing instrumented cpplus and rcplus built with mmsintegrate/make.sh at the MMS revision. The trial used the corresponding expanded mms8m runtime and build script, then mmsaudit and mmspause instrumentation with watch addresses 0300h through 1FFFh. On macOS use an empty backup suffix with sed -i. The EmulatorKit revision is b145b9003d94af73f92cca7f73c0ab1c6be6951d. Use the stock RCZ80_std.rom identified in the parent study. The wrapper assembles the lab steps for a fresh directory. The original runs used parallel sessions and an existing bootstrap. Transcripts omit incremental editor redraws. No disk images or production edits are included.
