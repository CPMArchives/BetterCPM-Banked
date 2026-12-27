# BetterCP/M Banked keyboard macros and remapping

Feasibility handoff • 27 December 2026 • cpmsim and RomWBW

## Assignment for the receiving thread

Investigate whether BetterCP/M can provide optional system-wide keyboard macros and remapping on both platforms while retaining the full 63 KiB TPA. Include a switchable US QWERTY-to-US Dvorak layout as the demonstration. Work autonomously through source review, isolated prototypes, measurement and a recommendation. Escalate only a consequential owner decision. No production integration, merge, release, firmware change or release date is authorized.

Start from current [Banked main](https://github.com/CPMArchives/BetterCPM-Banked). Record the exact commit, profile, toolchain, emulator and ROM identifiers. Use disposable copies of media. Read AGENTS.md and the engineering decision guide. Check the family register and pending queues, including EDR-0785 for applicability to input semantics. Capture decisions and rejected alternatives during the study under EDR-0861. Submit candidates to Engineering Assurance without assigning permanent numbers. Separate owner requirements from proposed tests and implementation choices.

## What counts as system-wide

A single configuration must work at the CCP, inside a running transient application and through public BIOS console calls. Demonstrate a shortcut that inserts editable text at the prompt, then use the same shortcut inside an editor without modifying that editor. Demonstrate a one-to-one remap through the same paths. Test macros and remapping separately and together.

Map BDOS functions 1, 6, 10 and 11 and BIOS CONST and CONIN to the actual platform back ends. Trace status, blocking reads, direct polling, typeahead, break checks and input redirection. Identify callers that bypass the OS via hardware ports or direct firmware calls. Report exclusions explicitly. A CCP-only solution or host keyboard preference cannot establish system-wide coverage.

## Dvorak demonstration

Use a known US QWERTY input source. With Dvorak selected, typing the physical QWERTY keys j d p p s without spaces should produce “hello”. Verify the entire printable mapping against a documented US Dvorak reference, including upper case, shifted punctuation and number-row symbols. Verify the reverse switch restores the original keys immediately. Test a terminal already configured for Dvorak to expose double translation.

Document what arrives at each input boundary. A serial character stream can support a layout translation for a known source layout, but cannot recover distinctions already lost at the terminal. Compare preserving control bytes with translating shortcuts by physical position. Check Ctrl+C, Ctrl+K, Ctrl+J, Return, Escape, Backspace, Delete and arrow sequences. Never translate the printable tail of an escape sequence by accident. Test a lone Escape, delayed bytes and an unknown sequence. Provide a reliable bypass independent of the active layout, including recovery after a bad configuration.

## KBD /SHOW demonstration

Prototype a read-only TCAP window that answers “What will this key do right now?” Read the active in-memory assignments, including unsaved changes. Show the source and active layouts, a compact keyboard diagram, and a selected key’s original character, translated character and macro. Use a second view for long macro definitions. Render control bytes as labels such as <CR> without executing them. Show inactive or shadowed bindings. Make dismissal work even with a remapped keyboard.

Demonstrate the same window in QWERTY and Dvorak, change a binding, reopen it and verify the display against actual input. Fit 80 columns by 24 rows. Follow [TCAP guidance](https://github.com/CPMArchives/BetterCPM-Banked/blob/main/docs/user/TCAP-BANKED.md) and TDEMO for capability discovery and borders. Use DEC line drawing only when selected, ASCII borders on ANSI or VT52, and a plain listing for BASIC or unavailable TCAP. Avoid changing the user's monitor setting.

Distinguish drawing a window from recovering the text behind it. Test cursor, attributes, character set and underlying contents on close. If a saved screen is unavailable, demonstrate an honest fallback and report the cost of exact restoration. Keep the viewer transient if possible. An interrupt-driven popup over another running application is a separate question and is not required for KBD /SHOW.

## Compare designs before selecting one

The [roadmap](https://github.com/CPMArchives/BetterCPM-Banked/blob/main/docs/engineering/BANKED-1.x-ROADMAP.md) lists independent optional extensions. The present leaf RSX interface lacks keyboard hooks. Confirm this against sdk/banked/README.md and the current build. Start with src/ccp/ccp.mac, src/banked/public-bios.mac, public-bdos.mac, batchinput.mac and the linked platform drivers. Inspect generated sources and maps as well as templates. TODO.md points to Pickles & Trout AUTOKEY and KEYXLATE as behavioral precedents.

Compare a shared console filter with banked tables against a minimal input hook dispatching to an optional resident extension. Use a prompt-only prototype as a coverage control if helpful. Compare one shared engine with independently loadable features. Measure idle cost, per-key latency, bank transitions, stack use, hook bytes, table and queue capacity, and memory returned on unload. Identify any new ABI or dependencies on MMS. Coordinate with concurrent CCP work without assuming a dedicated bank. Keep the existing RomWBW ROM and HBIOS proxy intact.

## Experiments and acceptance evidence

1. Establish unmodified baselines on ordinary 63K and 63K MMS cpmsim and supported RomWBW 63K configurations. Exercise 62K as a compatibility fallback. Use emulated hardware where necessary and label physical hardware unverified. Do not reclaim a RAM disk to make a design fit.
2. Prove the 0100h–FCFFh application region remains available. Run BIG and capture PASS 64512 through FCFFh, or an equivalent full-span write/read test. Repeat with both features active, after a warm boot and after unloading. Compare link maps, bank allocations and the 512-byte MMS resident limit. Report 62K results separately.
3. Log expected and observed bytes with a small transient probe. Repeated status calls must not consume input. Pending macro bytes must read in order without waiting for another physical key. Verify no loss, duplication or unexpected echo with polling, blocking and mixed BIOS/BDOS reads.
4. Compare matching triggers before and after layout translation. Test literal playback, conflicting mappings, self-reference, cycles, exact capacity, overflow, cancellation and physical input during playback. Include a macro with an explicit Return. Check that pending text cannot accidentally run at the next prompt after an abort or application exit.
5. Exercise nested shells, warm and cold starts, disabled mode, failed loads, unload during playback and recovery bypass. Test SUBMIT, XSUB, redirected input and serial or binary transfers for unintended translation. Keep browser fixes separate. Test directly on each guest console.

## Return to the owner

Provide a verdict per platform and feature, a measured comparison table, a reproducible demonstration, source changes on an isolated branch, test scripts, transcripts and map deltas. State the largest tested layout and macro set, unsupported input paths and remaining risks. If a target fails, identify the limiting resource and smallest viable alternative. Recommend whether to proceed and which decisions require owner judgment. Treat 1.4 as a possible target only.
