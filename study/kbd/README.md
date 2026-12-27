# Keyboard macros, remapping and KBD /SHOW

27 December 2026 · BetterCP/M Banked feasibility study · [assignment](https://github.com/CPMArchives/BetterCPM-Banked/blob/study/keyboard-macros-remapping/docs/engineering/BetterCPM-Banked-Keyboard-Macros-and-Remapping-Handoff.md)

**Proceed with one optional system-bank filter and a transient viewer.** Both guest consoles can do the work with 63 KiB intact. Keep this out of release media until input ownership, the bypass and fragmented placement have a maintained contract. The demonstration uses exact build addresses on disposable emulators. Never copy its commands to another system. No production code, firmware, website or published disk was changed. This is implementer evidence, pending independent assessment.

![Captured Dvorak viewer on an 80 by 24 DEC console](evidence/dvorak.svg)

The image comes from replayed guest output. The selected physical US QWERTY **j** normally produces **h**. A live macro shadows the translation and writes **hello**. This also explains why typing lowercase /show can itself invoke the macro. /SHOW still works with these bindings.

## What ran

The baseline is [a80c4436](https://github.com/CPMArchives/BetterCPM-Banked/commit/a80c44368694d5fe33a685f59ad6a42bbab68de8), the main tip at study start. Each base image was freshly linked. Only files on disposable copies were added. The harness compares the first 128 KiB with the original, runs STAT MEM and BIG before any keyboard install, repeats BIG after installation across warm return and again after unload. The full comparison matrix used the optional hook variant called guard. Later experiments below refine specific failures. They are separate builds.

| Guest profile | Macros, remapping, Dvorak, ED, batch | BIG before / active / unloaded | MMS kernel | Window |
|---|---|---|---|---|
| [cpmsim 63](evidence/cpmsim-63-guard.txt) | Pass | 3 × 64,512 | absent | BASIC |
| [cpmsim MMS](evidence/cpmsim-mms-guard.txt) | Pass | 3 × 64,512 | 512/512 active | BASIC |
| [cpmsim MMS + TCAP + shells](evidence/cpmsim-term-guard.txt) | Pass | 3 × 64,512 | 512/512 active | ANSI, DEC, VT52 |
| [RomWBW 63](evidence/romwbw-63-guard.txt) | Pass | 3 × 64,512 | absent | BASIC |
| [RomWBW MMS-capable](evidence/romwbw-mms-guard.txt) | Pass | 3 × 64,512 | 506/512 inactive | BASIC |
| [RomWBW TCAP + shells](evidence/romwbw-term-guard.txt) | Pass | 3 × 64,512 | 506/512 inactive | ANSI, DEC, VT52 |
| [cpmsim 62](evidence/cpmsim-62-guard.txt) | Pass | 3 × 63,488 | absent | BASIC |
| [RomWBW 62](evidence/romwbw-62-guard.txt) | Pass | 3 × 63,488 | absent | BASIC |

The 63K check reports **PASS 64512 through FCFFh** for 0100h–FCFFh. The 62K control uses the existing 62 KiB COM result and FC00h boundary. cpmsim MMS reported 122,240 free bytes and 8,704 pinned. Stock RomWBW's supported pool activation claims MD0. The assignment excludes that, so only the inactive kernel was exercised there. No RAM disk, ROM or HBIOS proxy was changed. Physical hardware remains unverified.

## Why the hook works

* [CCP](../../src/ccp/ccp.mac) uses private CONST and CONIN in its cancellation check and BDOS 6 in CCP_EDGET. Submitted commands follow CS_READ. A command editor alone misses applications.
* [Public BDOS](../../src/banked/public-bdos.mac) mirrors page-zero IOBYTE before character calls. [Unified BDOS](../../src/bdos/unified.mac) 11 reports pending input or BIOS status. Function 6 with E=FFh checks pending input and polls, then uses the common getter without echo. Function 1 blocks through the getter, processes Ctrl+C, printer toggle and pause, then echoes. Function 10 validates the user span, works in a private line buffer and can read [XSUB](../../src/banked/batchinput.mac) records instead. Cooked output itself polls for break and can prefetch a byte. This last path matters as much as keyboard input.
* [Public BIOS](../../src/banked/public-bios.mac) vectors 2 and 3 join the private table at 0606h and 0609h. [BIOCONST](../../src/banked/bios.mac) observes command flags and CRT routing. CONIN uses the selected monitor and masks to seven bits. The trial gives a waiting macro priority on CRT. Other routes go to the original handlers. Firmware and port clients below this table bypass it.
* Generated io.mac at 7800h has RX at +3 and STATUS at +6. The respective BC selectors are 0000h and 0200h. cpmsim's linear-private.mac reads ports 1 and 0. RomWBW wraps the 0FFF0h HBIOS call with the firmware interrupt vector. Host paste, browser handling, direct ACIA or port I/O and direct firmware clients are outside this contract.
* The [leaf SDK](../../sdk/banked/README.md) exposes named services. The linked leaf manager supplies no keyboard callback. Optional dispatch was tested with jumps in the same system mapping. A supported loader would need a reservation, checked version and ownership, atomic attach and detach, reset notifications and a read-only snapshot. These are proposals. No new MMS service or dedicated CCP bank is required by this experiment.

## Costs and trade-offs

[Map deltas](evidence/maps.txt) and [executed instruction counts](evidence/cpmsim-63-guard-cycles.txt) distinguish the operating budget from the assembler span. All variants occupy 384 bytes including padding. The linker reports the same 8,694-byte CCP in an 8,704-byte package. No additional bank, common byte or per-key bank transition was needed. The transient switches to the system mapping and back once per install, query or unload. Existing entry transitions still apply.

| Trial | Code bytes including adapters | Patched bytes | Idle status | Plain key | First macro byte | Waiting status / next byte |
|---|---:|---:|---:|---:|---:|---:|
| Direct control | 116 + 52 | 8 | 110 | 295 | 382 | 127 / 203 |
| Optional jumps with echo guard | 115 + 73 | 10 | 120 | 305 | 392 | 137 / 213 |
| Direct with guarded lookahead and saved pointer | 128 + 79 | 13 | 110 | 295 | 382 | 127 / 203 |

Numbers in the last four columns are added Z80 T-states in the filter, calculated from traced instruction paths with device work excluded. They are not wall-clock emulator measurements. At 4 MHz, 295 T-states take about 74 microseconds. No background scan or timer runs. Disabled status adds 83 or 93 T-states until unload, then zero. Status and continued playback need two extra stack bytes, physical input four. Output lookahead in the saved-pointer variant can nest four additional bytes of saved HL and a two-byte call, up to ten extra bytes relative to the original caller before its CALL. The original CALL already used two of those ten bytes. Firmware stack depth was not instrumented. The optional four three-byte jumps add 10 T-states per dispatched call. The two output-specific changes have separate costs outside these columns.

| Private system bytes | Use |
|---|---|
| 5800h–587Fh | Reuse cold installation check after startup. Restore original on removal. |
| 74A0h–74FFh | 95 printable entries and layout code, after the directory projection |
| 77B0h–77FFh | After the 686-byte log routine |
| 7EB0h–7EFFh | After the 173-byte drive map. 75 literal bytes including lengths, five state bytes |

An apparent 0E00h gap failed because disk reads overwrite it. 4EFFh–4FFFh belongs to Function 10. The four remaining spans are a proof of fit only. Recheck them against every future link, including replaceable CCP work. The saved-pointer version leaves only one spare code byte. Unload restores the four original jump operands, any break-check edits and the installation check, clearing the scratch spans. This ends use of 384 bytes and returns **zero** bytes to MMS. There is no allocator for the gaps. Splitting macros and remapping into separate consumers would duplicate ordering and lifetime work. One engine can switch either off independently. A separate-bank provider was not timed.

## Input results and limits

The reference was [XKB US dvorak](https://github.com/xkbcommon/libxkbcommon/blob/master/test/data/symbols/us), first two levels plus space. The test sent all 95 printable bytes through each guest, including shifted punctuation. Physical jdpps yielded hello. The reverse switch restored jdpps. Simulating an already translated terminal by sending hello yielded d.nnr. The guest sees bytes and cannot infer the host layout, modifier state or which of two keys produced an identical byte.

Source triggers are looked up before layout conversion. In the combined example j emits literal hello and h becomes d. A logical h trigger would instead follow h as layouts change. Source positions are predictable for a declared input layout and can shadow ordinary typing. Literal output avoids recursion. The self-reference @ and the # / % cycle emitted once each. The largest combined set was nine macros plus all printable translations. The longest single definition was 73 As and Return. A 75-byte body plus its length was rejected before installation. No secondary queue is needed. The state points into immutable playback text. A new physical x delivered after the ABC shortcut came last. The experiment does not establish burst losslessness on a real UART.

KEY alternates public BIOS CONIN and BDOS 6 after two BIOS and two BDOS 11 status checks. A separate fixture repeated status 256 times. The Function 10 test returned verx. ED saved VERX under its own uppercase policy. SUBMIT ASK and XSUB retained FROM BATCH and PRICE $5. The shell test entered MENU, FILES and a paused CCP, repeated the shortcut, resumed with WAKE and unloaded SHLL. Separate tests exercised a bad selection, automatic Return, editing with Backspace, Ctrl+C, warm and cold return and removal during playback.

Ctrl+C, Ctrl+K, Return, BS and DEL survived the mixed-reader test. Ctrl+J was 0Ah on cpmsim and 0Dh on the RomWBW emulator both before and after installation. Translating controls by key position would break established shortcuts and cannot reconstruct lost distinctions. The Escape state passed CSI, SS3 and an unknown numeric sequence with delayed bytes. A lone Escape is delivered immediately, but a following j was protected as a possible sequence tail. The next j became h. There is no universal serial delimiter. Arbitrary string escapes, malformed tails and terminal-specific sequences remain unqualified. Prefer explicit sequence definitions per terminal and a documented raw mode.

Ctrl+] disables the trial before printable lookup. It works even if a macro shadows a command letter. It is also the CCP Right alias and can be intercepted by a terminal. Do not ship that choice. A physical bypass queued during playback waits for the literal tail. Cold restart resets state independently. For transfers use KBD U before starting. The console already discards parity and cannot serve as a transparent eight-bit transport. No modem protocol was qualified. The below-BIOS cpmsim test preserved 7Eh, 60h and C1h. The attempted out-of-context RomWBW device call stalled, so the final RomWBW test covers public input, alternate routing and unloading only.

## Two defects that changed the design

1. After Function 1 read v from ver, echo had pulled e into UB_PENDING. The next prompt saw ekey. Clearing only the macro cursor on warm return was insufficient. The guard trial replaces the target at 6171h so UB_PUT defers break polling while text is playing. This passed single-byte exit and embedded-Return tests on both guests, but it delays physical break handling.
2. A physical trigger can first arrive during output. WATCH polls without reading and prints a period before returning. The guard let v escape. The look trial also intercepts the read at 6176h. It rewinds a newly started macro into the private cursor so ordinary typed q survives while synthetic bytes are cancelled at return. Tilde, automatic Return and a one-byte self-reference were tested. A managed terminal then exposed a register assumption after disable. Both guests stalled entering MONITOR BASIC after the first m. The preserve variant saves HL across the original device call and repeats that viewer test. A maintained implementation should use an explicit input origin and ownership contract, with no assumptions about private register use or a pointer high byte.

The experiment resets at warm and abort entries 4C03h and 4C0Fh. It does not establish cancellation for every resident-command or chained shell transition. Allow only a final Return in an initial user-facing macro format until command ownership is defined. Keep multi-command automation in SUBMIT.

## Viewer

KBD /SHOW copies the live table and pool without installing a monitor. Its unshifted diagram marks macros with an asterisk. The sample selector handles lowercase letters through the folded command tail and defaults to tilde. This is a read-only prototype with preassembled, unsaved profiles. It does not parse arbitrary definitions or distinguish all shifted keys in the selector. The second pane expands the full tested 74-byte body and prints Return as <CR>. Only the demonstrated literal alphabet and Return are supported. The viewer and all screen storage disappear at exit.

The TCAP client uses TDEMO discovery, the existing region code and styled stroke tokens. BASIC prints plain text. DEC alone selects line drawing. ANSI and VT52 use ASCII. Enter opens detail, Escape dismisses it and Escape closes the viewer. Across both platforms the 80×24 replay compared all cells, attributes and cursor after detail closure, checked the return to normal characters and verified the outer pane uncovered the viewer's own background. Exit positions the cursor at row 24, column 1. Starting the viewer replaces the previous terminal contents. The SDK stores 1,920 cells and 1,024 save bytes in the transient. Exact recovery of an unknown previous screen needs a cooperating terminal or continuous tracking, at least 1,920 character bytes plus attributes and cursor state. One bit of additional style per cell costs 240 bytes. No interrupt popup is implied.

## Reproduce

Use a fresh checkout of this study branch, Python 3.9, Udo Munk z80asm 2.1, git and cpmtools with raw-image support. From study/kbd point inputs at a verified 1.0.3 kit with disks/layout.json, disks/800 and source/demo/abi2/8000. Set KBD_LAB to a directory with Banked-linear/cpmsim and RC2014/{rc2014-usb,RCZ80_std.rom}. See [identifiers](evidence/identifiers.txt). All images must be disposable.

~~~sh
python3 -B audit.py
bash builds.sh
bash tcap.sh
bash final.sh cpmsim romwbw
~~~

The first command replays the archived window bytes, checks the preview and verifies stored transcript hashes and matrix markers. The remaining commands rebuild and run the optional comparison and the recommended feasibility variant. For one session run python3 -Bu run.py cpmsim term preserve view. Reuse the resulting scratch boot.img as a **copy** in the matching simulator. On RomWBW use the session.ide copy with the same stock ROM and boot unit 2. These are tightly coupled test commands. They change private vectors and must never run against unmatched media.

* Run KBD B. Press tilde, Backspace and r, then Return. VER runs. In ED DEMO.TXT enter insert mode, press tilde and the grave key, then Return. End insertion with Ctrl+Z and save with E. TYPE DEMO.TXT shows VERX.
* KBD M selects macros alone, KBD R remapping alone. KBD D selects US Dvorak. Type jdpps and observe hello. Clear with Ctrl+X. Ctrl+] disables the trial. KBD Q selects plain QWERTY and KBD U removes the filter.
* On a TCAP test image select MONITOR ANSI then KBD B and KBD /SHOW. Select MONITOR DEC and KBD X to combine Dvorak and macros. On a US QWERTY source type `vnh [:JS< c` to produce `kbd /SHOW j`. Use uppercase /SHOW to avoid the lowercase j macro. KBD L selects the capacity example. The harness changes only its own disposable monitor settings and restores BASIC.

[Recorded sessions](evidence/sessions.txt) contain one run name, SHA-256 and zlib-compressed base64 transcript per line. The frame archives hold compressed renderer bytes. [Run notes](evidence/notes.txt) identify controls, failures and retests. The original baseline and generated maps are reproducible from the kit. No firmware or third-party programs are bundled.

## Recommendation for Engineering Assurance

Keep one owner for playback and translation. Reserve space at link time and use ordinary labelled BDOS and BIOS calls before considering a public extension ABI. Keep the viewer transient. If system-bank space shrinks, remove the optional jump table first, then reduce the literal pool or provide remapping alone. Retain both TPA profiles. Production approval would require a bypass policy that preserves Right Arrow, explicit command and raw-transfer boundaries, an escape policy per supported terminal, loader failure and coexistence checks, and a single integrated qualification run. No version or release date is proposed.

## Follow-up requirement for implementation

KBD /SAVE and KBD /LOAD should let users save and restore the layout, remaps and macro definitions. The feasibility prototype has no profile file support. The [decision candidate](../../docs/engineering/decisions/pending/2026-12-27-banked-kbd-profiles.md) leaves the format and filename conventions open.
