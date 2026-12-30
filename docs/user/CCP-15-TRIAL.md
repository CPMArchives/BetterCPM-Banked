# Trying the Banked 1.5 command processor

Use a disposable, matched engineering image. This is a developer trial. Keep the released disk intact. The new BIOS and overlay refer to routines inside the experimental host. Do not combine them with a released command processor or install the trial on an existing system.

## Switch readers

The command processor starts with the default reader. To exercise the supplied alternative, enter these commands.

```text
VAR project=Banked
ALIAS greet=echo Welcome
CCP MINI
SHOW %project%
greet
CCP DEFAULT
ECHO %project%
```

MINI accepts SHOW as an additional spelling of ECHO. Both readers use the same editor, history, expansion, directory services, extensions and transient loader. Press Ctrl-K to step back in history and Ctrl-J to step forward. A previously installed RC2014 emulator may translate Ctrl-J to Enter. Use the matching host build. The ROM is unchanged.

CCP reads a one-record file from A0. If the name, header, size or checksum fails validation, the command reports **CCP refused** and the previous reader stays available. CCP DEFAULT requires no file. Reboot the matched image to restore the built-in reader if trusted replacement code malfunctions. A reboot discards unsaved session data. See the [programmer guide](../programmers/Banked-15-CCP.md) for the replacement file layout and extension interfaces. The older offline BCP1 installation process does not preserve a live session.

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
