# Phase C experiment · file services from a dedicated command bank

27 December 2026 · BetterCP/M Banked 1.3 · emulator evidence

The reference RCP ran DIR and TYPE in a second bank before and after a maximum-size program. All nine runs passed. The original CCP retained the console and invoked its copied dispatcher through the PROMPT chain. This isolates command extension calls. It does not demonstrate replacement of the whole CCP.

| Environment | Cases | Gate bytes per bank | Fixed MMS bytes | Maximum COM bytes |
|---|---:|---:|---:|---|
| cpmsim integration and factory copies, 62K | 2 | 192 | off | 63,488 |
| cpmsim integration and factory copies, 63K | 2 | 192 | off | 64,512 |
| cpmsim integration and factory copies, 63K MMS | 2 | 192 | 512 | 64,512 |
| RomWBW alternate seven-application-bank ROM | 2 | 198 | off | 63,488 and 64,512 |
| RomWBW stock ROM, isolated MD0 claim, 63K MMS | 1 | 198 | 506 | 64,512 |

The [placement study](https://github.com/CPMArchives/BetterCPM-Banked/pull/82) describes the images. All nine input hashes match its dedicated cases. Plain cpmsim requested another bank. MMS pinned 32 KiB, leaving 89,472 free bytes on cpmsim and 212,224 on RomWBW. Sweeps covered 89,216 and 211,968 bytes respectively. Stock RomWBW with MD0 intact has no spare application bank in that layout. No hardware was used.

## What ran

The mirrored gate at 4F00h uses separate stack pointers and checks remote SP on dispatcher return. The home FCB occupies 4FD0h–4FF3h. The 248-byte relay at 1900h in the command bank handles the trial subset of CALL 5. It moves 36 FCB bytes each way, copies successful search and sequential read records from system DMA 0080h to the package DMA, and returns a local 15-byte DPB snapshot. The guest emits a tilde after checking 64 sectors per track and block shift 5. A caret marks successful close. Unsupported calls, geometry mismatches, failed closes and remote stack imbalance produce an exclamation mark that fails the harness.

Each pass checked DIR RELAY.TXT, TYPE of a 138-byte payload terminated by Ctrl-Z, TYPE of two distinct 128-byte records ending at physical EOF, a missing file returning NO FILE and successful reread. The second pass followed BIG, a rejected oversize load, RSX LIST with NDR and any MMS sweep. VER distinguished resident dispatch from explicit transient calls. HELLO ran again after unlinking and reinstalling the test chain.

The first TYPE showed an unsupported call. The linked RCP listing includes function 16 even though the nearby source snapshot differs. Adding a close marker exposed a copy of stale DMA on successful close in the prototype. Close now skips record copying. The final runs used RCP binary SHA-256 68c8c62eee24e5336d44cf116ecc0d239dfdd95188fea9ac3b6fe554ef02d60c.

## Reproduction and limits

The archived probe is a laboratory fixture. It requires the matching Phase A/B integration images, source tools, paired module binaries, simulator layout and ROMs. It is not a standalone build or a utility for working media. In the original fixture the script is phasec/probe.py. Arguments correspond to the hyphen-separated profile fields in results.csv. Run with Python assertions enabled. The stock ROM MMS case initializes and detaches an empty disposable MD0. Keep it isolated from real media.

The CSV records hashes of initial media, PLACE.COM and raw terminal captures. A second host check scanned the captured bytes for ordered markers and exact payloads. These are implementer checks. No independent review is claimed.

The gate assumes matched addresses, trusted inputs and a synchronous console. It selects the default system DMA and does not preserve arbitrary prior DMA. Normal return is evidenced by stack checks and subsequent commands. Interrupts, cancellation, writes, nested shell ownership, arbitrary callers and fallback admission remain open. PLACE and DROP still operate on the complete trial chain. A production loader, individual unload, runtime bank negotiation and a replaceable CCP remain separate work.
