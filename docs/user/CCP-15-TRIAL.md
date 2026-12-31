# Using the Banked 1.5.1 command processor

Use a complete matching disk. Keep the previous installation and backups intact. The resident host, BIOS, overlay and Bank 2 segments must match.

## Moving from 1.5

The built-in editor is always available. Remove `CCP MINI`, `CCP DEFAULT` and other reader selections from startup files and scripts. Replace MINI's `SHOW` with `ECHO`. For example, use `ECHO %project%` to display the value of the project variable. A leftover .CCP file on A0 no longer installs a live reader. An independently installed command called CCP can now receive those lines through normal command resolution.

Press Ctrl-K to step back in history and Ctrl-J to step forward. An older RC2014 emulator may translate Ctrl-J to Enter. Use the matching host build. No ROM change is needed.

See the [programmer guide](../programmers/Banked-15-CCP.md) for command extensions.

## Restore definitions or locations

EPUSH saves the current variable and alias table. EPOP restores the last saved table. They do not change drives, users, search locations, named directories or history. Two snapshots fit in the current build.

PUSH records the current drive and user. POP returns to the last recorded pair. Eight pairs fit. Only the selected stack changes. A full stack refuses another push. An empty stack refuses a pop. Neither operation saves files or permanently changes the boot configuration.

```text
VAR project=Outer
EPUSH
VAR project=Inner
PUSH
1:
EPOP
ECHO %project%
POP
```

Starting at A0, the echo should print Outer while still in A1. POP then returns to A0. Use VAR /SAVE before a cold restart if definitions need to survive it. VAR /MERGE retains unrelated definitions. VAR /LOAD replaces the table.

## Manage extensions

CPX LIST reports the ordered profile. It starts with RCP.CPX. There are four entries including RCP. The carrier allocation check can refuse a package before all entries are used. CPX packages do not consume the seven optional RSX admissions.

Put a matching Banked CPX 2.0 carrier on A0 before running CPX LOAD with its stem. CPX UNLOAD removes the named entry. The following example assumes compatible EXAMPLE.CPX and UPDATED.CPX files. They are illustrative names.

```text
CPX LIST
CPX LOAD EXAMPLE
CPX LIST
CPX SWAP2 UPDATED
CPX LIST
CPX UNLOAD UPDATED
```

Use SWAP1 through SWAP4 according to the current list, counting from one. In this example EXAMPLE must be second. The replacement must have a different stem and must not already be installed. Keep both backing files until you have checked the result. A successful exchange starts with fresh state in that position. It does not transfer application-specific data between unrelated packages.

The installer checks the file before requesting a change. Initialization occurs on reconstruction. If it fails, **CPX load rolled back** reports that the prior profile has been restored. After an interrupted initializer, invoke CPX LIST to trigger recovery and check the inventory. Reissue a command only after checking whether it ran. Replacing a backing file directly bypasses this recovery mechanism.

## Recover a boot image

The high and low command processors use B2HI.SYS and B2LO.SYS respectively. A failed read or checksum selects the matching .BAK copy. If both fail, restore a complete matched image from a known good copy before rebooting. Do not mix files from different builds. Do not swap live storage while the system owns it.
