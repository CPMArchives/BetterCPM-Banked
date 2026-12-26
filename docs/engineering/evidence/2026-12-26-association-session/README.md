# Engineering Assurance handoff for CONFIG file associations

26 December 2026 · BetterCP/M Banked · Optional three-level shell build

## Integration order

Review this source change on [PR 66](https://github.com/CPMArchives/BetterCPM-Banked/pull/66) at `a2c1f93fc48adc7b3fb37918d25c7e7b33945dfb`. Promote the shell recovery work before the association change, or take their combined tree. The association build incorporates session accounting from the [ECP studies](https://github.com/CPMArchives/BetterCPM-Banked/pull/65), automatic recovery and queue observation. Avoid applying those prototype patches a second time. Earlier design candidates are in [PR 39](https://github.com/CPMArchives/BetterCPM-Banked/pull/39). Consolidate the [integration candidate](../../decisions/pending/2026-12-26-association-ecp-session.md) under EDR-0861. Independent assessment, final release integration, merge and publication belong to Engineering Assurance.

Enable `--associations` in the [shell media build](../../../../profiles/associations/README.md). Existing default builds keep their previous behavior. Ship the boot tracks, CONFIG, HELP, shell and A0:ECP.COM together. A clean installation has an empty registry. Users manage it from [CONFIG /ASSOC](../../../user/ASSOCIATIONS.md). A separate ASSOC.COM is unnecessary.

## Qualification

| Emulator | TPA in bytes | Fixed MMS code | Main commands | Write fault runs | Packaged boot and session runs |
|---|---:|---:|---:|---:|---:|
| cpmsim 63K | 64,512 | 512 | 48 | 6 | 2 |
| cpmsim 62K | 63,488 | disabled | 46 | 6 | 2 |
| RC2014 RomWBW 63K | 64,512 | 506 in a 512-byte slot | 49 | 1 | 2 |
| RC2014 RomWBW 62K | 63,488 | disabled | 44 | 1 | 2 |

The [test profiles](profiles.json) record component sizes and hashes. The [media comparison](media.json) records packaged disk hashes, control hashes and serial trace digests. Both RomWBW rows use the same dual-boot image. Separate control builds confirm identical common memory and fixed MMS bytes. Three independent builds of each test disk match. The packaged images also match a clean source export. Keep the private test traces and original reference programs outside release media.

- Native COM priority, script order, ambiguous names, user and drive qualifiers, modes B and C, relative writes and restoration on normal return and Ctrl-C were exercised. Disk checks compare original files and the precise set of permitted additions.
- The original 1,280-byte Digital Research SUBMIT was checked by SHA-256 and read back from private media. The supplied SUBMIT and the DRI reference both ran cross-directory scripts. Staging tests cover abort, retry, stale queues and clean relaunch. The cpmsim runs also cover cold starts, occupied registry names, damaged overlays, a full table, menus and the extended shell suite.
- Every packaged profile ran a maximum-size application below three live frames. In a separate boot, each of two equal-count script replacements left one unit after dispatch. A damaged helper blocked execution and a stale wake. A second failure during queued work suppressed the pending document and sibling command. After repair the fourth nested lookup was refused when the allowance ran out. A fresh command completed with two units at all three returns.
- The decision checker used a byte-matched copy of the current family register because the shell could not resolve GitHub. The decision test suite passed seven tests with one skip.

## Release checks

While the helper remains unreadable at both launch and prompt acquisition, the paused-shell test prints `SH IO` twice. It refuses the application and the stale wake. The pending-work case prints it once. All four serial captures agree.


These tests synchronize on the PR 66 editor redraw. When combining with the separate EDR-1102 console work, update the prompt matchers in cases.py, cold.py, media.py and menu.py to the release editor before rerunning. Preserve the console fix.

Repeat the [reproduction commands](../../../../profiles/associations/README.md) on the final release tree, especially after changes to the CCP, shell, CONFIG, file adapter, console or ECP. Review the protected decoder at 0500h, selector dispatch at 0530h, queue observer at 0580h and reuse of 1C00h by the two checked overlays. The observer handles successful A0 file operations through the adapter. Raw sector edits bypass it.

Use disposable emulator disks. RomWBW memory activation can overwrite MD0. Physical hardware, four-level experimental shells, concurrent switching, a real ZEX interpreter, torn writes and repeated media failures remain outside this qualification. ZEX precedence used a substitute handler. This handoff makes no claim about a separately assembled release image.
