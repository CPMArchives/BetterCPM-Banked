# BetterCP/M Banked extension ideas

Updated 23 December 2026. These candidates have no assigned OS milestone.

## Independently released RSX utilities

Develop these alongside Banked and publish each when ready. Include the
supported Banked versions, memory requirements, installation and removal
instructions and a small test with each utility.

- Scrollback buffer — review text that has scrolled off the terminal.
- Keyboard macros — replay a sequence of keystrokes with a shortcut.
- Keyboard remapping — translate individual keys for a preferred layout.
- File timestamping — record file dates and times on compatible media.
- Console output recording and redirection — capture a build or diagnostic
  session to a file or supported peripheral when the required I/O hooks exist.

RAM disk support is already built into Banked for cpmsim and RomWBW.
Consider each utility's requirements for input, output or filesystem
hooks before choosing its implementation. The
[Z-System productivity programme](BANKED-1.x-ROADMAP.md#z-system-productivity-programme--approved-roadmap-scope)
records the additional I/O-service goals; the current leaf RSX format does
not establish general I/O interception.

## Sample RSXs

Consider shipping one or two working examples with source, a client and
instructions for loading, exercising and removing the service. Start with
the existing [Banked SDK](../../sdk/banked/README.md).

- COUNTER demonstrates state surviving separate invocations of a program.
- CRC demonstrates sharing a lookup table while the caller keeps its own running result.

## RSX candidates for evaluation

| Service | Possible use |
| --- | --- |
| Extended memory management | A debugger and editor could request storage outside the TPA. |
| Compression and decompression | An archive manager and a viewer could share a decoder. |
| Mathematical routines | Language runtimes could share arithmetic or conversion routines. |
| Terminal capabilities and screen management | Editors and viewers could share terminal descriptions. |
| Clipboard | Copy a line in one application and retrieve it in another. |
| Date and time | Applications could share calendar conversions and clock conventions. |
| Timer | Start timing before a build and read elapsed time afterward. |
| Application bookmarks | Resume reading a file in another viewer. |
| Database access | A catalog and a report generator could share record access. |
| Network communications | Multiple clients could use a common transport service. |
| Printing and spooling | Applications could share printer settings and a print queue. |

For each proposal, identify two clients and check data transfer, memory
ownership and cleanup on warm boot or unload. The current optional leaf
interface has 128 bytes of mutable state per service and forbids direct
BDOS and BIOS calls. A print queue also needs a way to keep draining.
Evaluate any required system changes before scheduling the work.

## CPX candidates

Explore an optional UNIX.CPX alongside RCP.CPX once dynamic CPX loading
is available. Retain native drive/user and named-directory addressing.

- Try `pwd`, `cd`, `ls`, `cat`, `head`, `tail` and `wc` first.
- Test `cat` with multiple files and `wc` with CP/M text ending in Ctrl-Z.
- Consider `cp`, `mv` and `rm` after defining wildcard, overwrite and
  cross-drive behavior. Check collisions with existing commands.
- Consider directory stacks and command history separately.
- Treat pipes, redirection and shell syntax as separate command processor
  design questions. Keep the 62 KiB TPA as a qualification requirement.
