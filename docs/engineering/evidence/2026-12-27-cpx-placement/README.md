# Dynamic CPX 2.0 · Placement study

27 December 2026 · BetterCP/M Banked · Phases A and B · experimental

## Finding

A dedicated bank carried the existing CCP dispatcher, the full reference RCP image and HELLO simultaneously. RCP handled VER and HELLO echoed its tail on both sides of maximum-size program execution. A small shared-bank handler worked on every tested profile. Keeping the counted system components in that bank leaves too little space for the full reference pair, even before adding a loader.

Prefer a dedicated bank for the next interface experiment. Preserve a working system with PROMPT and transient commands when no bank is available. The project owner has yet to decide whether dynamic CPX must also run on a stock three-application-bank RomWBW configuration with its RAM disk intact. No automatic MD0 claim, firmware change or increase to the minimum memory configuration follows from these tests.

## A. Trace and budget

The trial used six isolated 1.3 integration links with the PR #79 prompt change, plus copies of all three held cpmsim r2 disks. These engineering builds use the association and shell integration fixture. They are not a clean build of current main. Source material came from the local 1.3 integration tree, including the staged association changes, and the Banked builders used for the PROMPT study. The input, trial media and serial hashes are in [results.csv](results.csv). The two cpmsim sets are distinct controls.

Cold launch loads and checks an 8,704-byte CCP at 1E00h–3FFFh. The linked body accounts for 8,694 bytes, plus a two-byte CRC. P_COLD selects P_CPX at 3382h. The published CPX head is at 1886h. The ordinary dispatcher at 2D5Eh walks descriptors, offers the command at 3CF8h with its length at 3CF7h and accepts a carry result. Core handling precedes CPX. Explicit transient prefixes bypass it. A miss proceeds to transient lookup and potentially the extended resolver. The shell input and launch overlay borrows 1C00h–1DFFh. It cannot store persistent packages. PROMPT retains its template and rendered line at 1718h–1797h.

The CCP stack spans 7000h–70AFh. Session data occupies 70B4h–72FFh. Launch changes stacks and supplies the application with its private lower memory plus the rest of the TPA. On normal return the console validates guards, restores the session and re-enters the retained CCP. The experiment registered handlers from a transient and re-entered them after other programs. No program depends on an extension surviving inside the application area.

### Private bank accounting

| Profile | Private window | Uncounted bytes | Largest uncounted gap | Shortfall for both raw modules |
|---|---:|---:|---:|---:|
| cpmsim 62K | 32,768 | 4,286 | 1,024 | 4,072 |
| cpmsim 63K | 36,864 | 7,053 | 2,806 | 1,305 |
| cpmsim 63K MMS | 36,864 | 6,548 | 2,806 | 1,810 |
| RomWBW 62K | 32,768 | 4,194 | 1,024 | 4,164 |
| RomWBW 63K | 32,768 | 4,211 | 1,024 | 4,147 |
| RomWBW 63K MMS | 32,768 | 3,706 | 532 | 4,652 |

Each accompanying map counts non-overlapping linked allocations and selected workspaces kept in place during this comparison. The largest gap is the longest interval outside that set. Some uncounted bytes still have live uses, including temporary stacks, firmware or BIOS buffers and startup state. The comparison generously treats every uncounted byte as available after perfect compaction. It allows relocation of the counted components without shrinking them. Moving services elsewhere, splitting commands, shrinking RCP or reclaiming more code by lifetime would require a different study. The cold recovery dialogue overlaps runtime memory and was not added again. The loader's filesystem workspace also remains in use.

Reference builds from tools/build_rcp_cpx.py and tools/build_hello_cpx.py gave 8,213 and 145 raw bytes, 8,448 and 256 page-rounded bytes, and 744 and 9 relocations. The raw total is 8,358. These measurements concern executable images. They exclude carrier headers, transient relocation data, a production directory and new service code.

## B. Execution tests

**Shared placement (A).** The host relocated HELLO to 4F00h. A disposable guest installer placed its descriptor after PROMPT. The 145-byte handler ran directly in the system bank. Bank 0 retains the console, decoder, drive tables, BDOS and session state. The gap is a trial address, with no general reservation contract.

**Dedicated placement (B).** The original CCP still handled input. Its next descriptor entered a mirrored routine at 4F00h. That routine copies the length and command through registers, switches stacks and invokes the dispatcher in a second copy of the complete CCP slot. RCP starts at 5000h, HELLO at 7100h and the private stack grows down from 8000h. The mirrored code and descriptor occupy 150 bytes on cpmsim or 156 on RomWBW, with saved stack pointers at the end of the page. The study reserved the whole page in both banks. The header at 1886h in the dedicated bank points to RCP, followed by HELLO.

The relay returns to the system bank for character output. It implements BDOS 2 and 9 only. The proof crosses banks for each command byte and each output character. A buffered design may be faster. No timing threshold or production ABI is established. No additional permanent common code was required for these calls. The original 768-byte 63K top reserve was unchanged. A production implementation needs stack guards, block transfers and interrupt and abort review. The original CCP was retained, so this does not establish a complete move of the command environment or any reclaimed Bank 0 space.

| Tested configuration | Shared HELLO | Dedicated RCP VER and HELLO | Dedicated storage source |
|---|---|---|---|
| cpmsim 62K and 63K | Pass | Pass | Requested a thirteenth emulator bank, used bank 12 |
| cpmsim 63K MMS | Pass | Pass | Pinned 32 KiB of the managed pool in bank 13 |
| Stock RomWBW 62K and ordinary 63K | Pass | No spare application bank | All three application banks already assigned |
| Stock RomWBW 63K MMS active | Pass | Pass | One bank after explicit MD0 claim in a disposable emulator session |
| Alternate seven-bank RomWBW 62K and 63K | Separate stock control | Pass | Existing lab ROM provided a fourth application bank |

The plain cpmsim 63K split allocates a 36 KiB physical window for the extra bank. The prototype uses only its first 32 KiB. Stock RomWBW offers three application banks and a 256 KiB MD0. The separate seven-bank ROM has a 128 KiB MD0. Neither ROM was modified. On the stock MMS trial the existing device checks ran after explicitly initializing and detaching an empty test MD0. This made the whole MD0 unavailable as a disk. The additional CPX charge within the managed pool was 32 KiB. The MMS installer and allocation bitmap were changed only in disposable trial media.

### Measured MMS impact

| 63K MMS | Fixed code / slot | Free with A | Free with B | Maximum request swept with A / B |
|---|---:|---:|---:|---:|
| cpmsim | 512 / 512 | 122,240 | 89,472 | 121,984 / 89,216 |
| RomWBW | 506 / 512 | 244,992 | 212,224 | 244,736 / 211,968 |

Each B trial marked physical units 256–511 unavailable and charged them as pinned. Pinned bytes rose from 8,704 to 41,472. Each MMS run wrote and reread the remaining maximum allocation, released it, checked free memory and invoked the handlers again. The fixed bytes matched the linked 512-byte slot. Unlinking the trial chain does not release the pinned bank.

## Evidence and limits

All 18 final cases completed. Six shared and dedicated comparisons on cpmsim integration builds were repeated on held factory copies. RomWBW added two shared stock runs, two stock MMS runs and two dedicated runs on the alternate ROM. The harness checked HELLO absent before placement, arguments, explicit :VER and .VER, BIG, one record too large, RSX LIST with NDR, re-entry, unlink, ordinary VER and a second placement. BIG checked 64,512 bytes through FCFFh or the 63,488-byte fallback. OVER reported FILE WILL NOT FIT. Dedicated RCP printed the reference banner BetterCP/M 1.3. Explicit transient VER and VER after unlink printed BetterCP/M Banked 1.3. This distinction identifies the dispatch path. The reference RCP banner is unsuitable for release.

Initial harness attempts expected different rejection wording and the old cursor redraw. The emulator reported the correct rejection and the held kit used the revised prompt. The final tests use the observed profiles. A second script checked the ordered serial events and the actual CCP copy inside each dedicated installer. This is implementer evidence, without independent assessment or physical hardware testing.

The experiments used prepared relocation data and matched absolute addresses on disposable media. PLACE and DROP are laboratory helpers. DROP disconnects the entire trial chain. No CPX.COM LOAD, independent UNLOAD, startup policy, fallback negotiation or complete replacement CCP was implemented. There is no assurance yet for operations on files, nested-shell inheritance, interrupted bank transitions or coexistence with every RSX. EDR-0257 remains open.

Next, establish the bank ownership contract before tying the design to a physical address. For Phase C require a real file-service transfer across the bank boundary, including FCB, DMA and DPB handling, error return and restoration of caller bank and stack. Preserve a working prompt when admission fails. Keep the 62K fallback and the 512-byte fixed MMS limit.
