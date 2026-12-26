# BetterCP/M Banked — System-wide clipboard handoff

25 December 2026 · Independent development investigation · cpmsim and RomWBW RC2014

## Opening brief for the new thread

Design and qualify a session-wide clipboard for BetterCP/M Banked. Start with a user copying text in one program, exiting it, and pasting the same text into two subsequent programs. The second paste must still work after the first consumer exits. Demonstrate that a failed replacement leaves the original available. The owner considers this a potential selling point. Establish what works before making compatibility claims.

Use the current BetterCPM-Banked repository instructions, especially AGENTS.md and EDR-0861. Submit candidate decisions for central consolidation without assigning permanent numbers. Explain assumptions, alternatives and risks. Begin in isolation on disposable media. Report measured costs and remaining decisions before production integration. The MMS thread retains Q7.6 through Q10.

## Decisions to inherit

- Execution is sequential. The CCP can reinvoke a shell after running another program. Task switching and virtual consoles remain deferred under EDR-0101 and EDR-0171.
- Q7.1–Q7.4 assign OS-managed identities on demand. Temporary allocations belong to the invocation. Explicitly retained shell state belongs to the logical shell instance. Reclaim the departing owner's allocations on exit or recoverable abort. Preserve surviving owners over warm boot. Cold restart reinitializes MMS.
- Q7.5 retains one owner per object. Authorized transfer revokes the previous owner's access. Keep publication and discovery above MMS. General shared writable memory is deferred. A clipboard investigation is authorized. Placement, commands, formats and release are open.
- A shell's private selection, a one-use command result and a clipboard have different lifetimes. The clipboard must outlive its producer and the originating shell to be session-wide. No general named-object directory is required for the first experiment.

## Proposed first prototype

Give one service its own long-lived identity. Expose one current item, a format and an exact byte count. Prototype bounded chunk reads, query, staged replacement, cancellation and clear. Use mediated reads for repeated paste. Never publish a raw address or private slot. Writable MAP cannot enforce a read-only loan. A consumer wanting a writable copy can allocate one independently.

1. Accept a new item into temporary storage. Validate offsets, length, format and completion. Keep the previous item readable.
2. Publish only after successful completion and ownership acquisition. A whole-object handoff can avoid a copy if the producer relinquishes it. Never release the only good item to make room without an explicit destructive operation.
3. Retire the old item after publication. Track failed cleanup. Cancel an unfinished update on producer abort. Ensure replacing or clearing an item during a multi-call read cannot silently mix versions.
4. Clear on explicit request and cold restart. Define unload, user/session change, sensitive text and data-clearing policy before release. Logical deletion need not erase physical RAM. This cooperative system does not isolate hostile programs.

These are proposals. Compare staging a second item, adopting a completed allocation, and using a temporary file under tight memory. Distinguish insufficient data units, slots and extents. A clipboard in a high-numbered slot can keep the descriptor table expanded after other programs exit. Measure that effect.

## Three paths to usefulness

| Path | First demonstration | Questions to settle |
|---|---|---|
| Command-line utility | Load a file, show type and length, save twice, clear | Proposed CLIP commands such as LOAD, SAVE, INFO and CLEAR. Avoid assuming shell redirection. Define overwrite confirmation and file errors. |
| Native clients | Two small independent programs exchange text, then a shell and editor | Define discovery, version, errors, cancellation and exact byte conventions. Test multiple shell instances. |
| Legacy paste | Deliberately queue text into one selected unmodified application | Compare BDOS console status, character input, buffered input and direct BIOS paths. Programs polling hardware may bypass interception. Identify each working application and version. |

Start with text. Decide CR/LF conversion, tabs, embedded NUL, Ctrl-Z and CP/M record padding explicitly. Preserve the exact original byte count internally. A conventional file may lack that information. Offer binary only after byte-exact round trips work. File lists and structured formats can follow a demonstrated need.

Legacy paste is an optional separate experiment. Require deliberate activation, a visible cancel path, bounded delivery and a known recipient. Never let queued input spill into the CCP or another program after exit, abort or warm boot. Test control characters, command execution risk, console polling, escape sequences and recursion. Console input interception alone cannot copy selected text out of a legacy program. No WordStar compatibility claim has been established.

## Placement and resource constraints

Compare an optional RSX with a shell-managed prototype and a dedicated OS service. An RSX could keep code optional and callable across shell changes. It needs a safe dispatch path, identity, unload rules and reentrancy checks. A utility alone needs a surviving owner for its data. A shell-only implementation risks losing the item on exit. No RSX location or public BDOS number is approved.

The current MMS is an isolated Z80 implementation. Production owner binding, automatic cleanup, XSUB relocation and public calling conventions remain outstanding. Use a test harness to model missing hooks and identify every simulated behavior. Do not call private slots from a released utility.

| Measured resource | cpmsim EXX | Optional cpmsim DMA | RomWBW RC2014 |
|---|---:|---:|---:|
| Fixed bytes used of 512 | 512 | 512 | 499 |
| Remaining contiguous service bytes | 422 | 423 | 462 |
| Tested TPA bytes | 64,512 | 64,512 | 64,512 |

These margins belong to MMS. No clipboard budget is allocated. Preserve the 63 KiB profile and leave the separate 32-byte gap uncommitted. Expanded guests tested 8 MiB in 128-byte units. Discover actual available capacity. The current private transfer count is 16 bits, so split larger items. The table has 32–255 seven-byte slots and 544 minus current width extent positions. A single object may need several extents. Repeated paste must not consume another descriptor indefinitely.

## Qualification and handback

- Run on independent copies for expanded cpmsim EXX and RC2014 RomWBW with original ROM. Report optional DMA separately. Distinguish stock hardware, expanded emulators and physical qualification.
- Cover empty versus absent, 1, 127, 128, 129, 65,535, 65,536 and 65,537 bytes, large items, fragmented memory, repeated replacement and exhaustion. Verify content byte for byte. Record memory and slot counts before and after.
- Exercise producer exit, consumer abort, warm boot, shell reinvocation, failed publication, cancellation, stale references, service removal and cold initialization. Verify no partial item, leaked allocation or unintended paste. Test one intentionally broken case to prove the checks detect a fault.
- Repeat BIG through FCFFh and storage regressions with the clipboard populated. Measure installed bytes by bank, transient workspace, peak data storage, throughput and cleanup time. Return runnable sources, logs, decisions and a short demonstration with precise compatibility limits.

## Starting evidence

The study branch is decisions/mms-table-comparison in [BetterCPM-Banked](https://github.com/CPMArchives/BetterCPM-Banked/pull/22). Check its current revision before starting. The following links pin the evidence that informed this handoff.

- [Dynamic table experiment, results and harness](https://github.com/CPMArchives/BetterCPM-Banked/tree/c93e09583caa0dab5da55a642568b847bdd9282e/tools/studies/mmsobjects)
- [Owner lifetime approval](https://github.com/CPMArchives/BetterCPM-Banked/blob/c93e09583caa0dab5da55a642568b847bdd9282e/docs/engineering/decisions/pending/2026-12-25-mms-q7-lifetime-approval.md)
- [Q7.5 exchange approval](https://github.com/CPMArchives/BetterCPM-Banked/blob/c93e09583caa0dab5da55a642568b847bdd9282e/docs/engineering/decisions/pending/2026-12-25-mms-q75-approval.md)
- [Banked roadmap and sequential shells](https://github.com/CPMArchives/BetterCPM-Banked/blob/9d3dea7fee4802bfd3d4ce8ceeb56b223d4b5eb6/docs/engineering/BANKED-1.x-ROADMAP.md)

Reconcile with the Nested Shells, RSX dispatch, console and command-environment threads. Keep the user-facing clipboard separate from private shell state and from any later host clipboard bridge.
