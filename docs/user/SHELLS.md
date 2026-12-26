# Nested shells for BetterCP/M Banked 1.3

This optional evaluation build lets a menu run a file selector, let the selector run a program and then return through both screens. The foreground program gets the entire TPA. The CCP reloads each parent and gives it a small saved record so it can rebuild its display. A parent cannot keep live code, a stack or unsaved editor text in the TPA.

![Shell launch and return paths](SHELLS.svg)

[Editable Mermaid diagram](SHELLS.mmd)

## Try the examples

Boot a copy of the matching shell image. At the ordinary CCP prompt enter

```text
RSX LOAD SHELL
MENU
```

Choose **1** for FILES. It shows up to nine directory entries in the current drive and user area. Choose a file by number. Enter **ECHO** to print its name safely, or **TYPE** for a text file. When FILES returns, the asterisk marks the selected row. Directory changes can move a different file into that row. Choose **X** to return to MENU. Another **X** returns to the ordinary CCP. Up to three shells can be active.

Choose **P** at either screen for a temporary CCP prompt. Run ordinary commands there. **WAKE** resumes the paused screen. **SHCLEAR** discards every level, including a paused shell. Once the stack is empty, **RSX UNLOAD SHLL** removes the service. SHELL is the disk filename and SHLL is the service ID. An active stack prevents removal and replacement. A cold boot loses shell state. Keep the service installed between uses to conserve RSX admission slots.

## Customize the menu

Keep MENU.CFG in the current directory. Each line is a command. Use printable ASCII, CR/LF endings and a CP/M end-of-file byte (1Ah). The example reads the first 128-byte record and displays up to nine commands. Keep every command within 125 characters and the entire menu within that record. The supplied entries run FILES, VER /V and STAT MEM. FILES appends a space and the selected filename to a command of up to 110 characters. These examples use the shared command environment. A child may change the current drive, user area or path.

## Recovery

Existing SUBMIT records and pending commands run before the next shell action. An unavailable parent, an interrupted registration or a return without a claim cancels the chain. **Shell cancelled** reports this at the CCP. A refused fourth registration leaves the other three levels available. If a shell cannot start, check **RSX LIST** for SHLL 1.0 and confirm that the matching shell-enabled system disk is in use.

**SH IO** reports a failed read or checksum of the CCP helper. The CCP refuses COM launches until the matching boot media is readable again. The first successful shell lookup after repair discards the interrupted stack, including paused work. Enter MENU to start again. Keep shell executables and their disks in place until exit. The CCP remembers the drive, user area and COM name. It cannot distinguish another file substituted under the same name.

MMS is optional to a shell client. The high layouts retain the MMS facilities described in [MMS.md](MMS.md). The 62K fallback runs these shells without MMS. Testing used emulators and disposable media.
