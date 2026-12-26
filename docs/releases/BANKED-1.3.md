# BetterCP/M Banked 1.3

## Choosing a disk

The cpmsim kit includes three independent profiles. Run `sh Start.command mms` for the complete 63K system with MMS and selectable terminals. Use `sh Start.command 63` for ordinary 63K or `sh Start.command 62` for the smaller BASIC fallback. The launcher defaults to ordinary 63K. Run it from a fresh extraction and keep your previous working disks.

RomWBW Standalone and Slices each have an ordinary edition and a separate MMS edition. Only the 63K side of the MMS edition includes terminal selection. Leave MD0 untouched on equipment with data. Use disposable emulated media for testing. See MMS.md before activation.

## What to try

- Run `VER /V` and `STAT MEM DETAIL` to identify your system.
- Run `RSX LOAD SHELL` and then `MENU`. Three sequential levels can return through their callers. SHELLS.md explains how a parent rebuilds its screen.
- Use `CONFIG /ASSOC` and `HELP ASSOC`. The initial list is empty. Keep the supplied ECP.COM on A0 with the matching boot tracks, CONFIG and HELP. See ASSOCIATIONS.md for handler policy and queue recovery.
- On the full 63K profile run `MONITOR ANSI` and `TDEMO` on an 80 by 24 ANSI display. Use `MONITOR DEC` only when the host supports DEC Special Graphics. `MONITOR BASIC` restores the startup mode. See TCAP-BANKED.md.
- The SDK includes examples for MMS, nested shells and TCAP. The ECP exchange is internal to this build.

Install matching system media as a unit. Back up your previous installation and use a copy for upgrades. Four-level shells, concurrent tasks and automatic import of Z-System terminal libraries are outside this release.

## Memory beyond the 63K TPA

The optional memory manager gives applications space for objects, reservations and temporary mappings without taking space from the 64,512-byte program area. Programs must request this storage through the MMS interface. Ordinary CP/M applications continue to run in the TPA.

For cpmsim, extract into a fresh folder and run `sh Start.command mms`. The ordinary 63K profile remains the default. The 62K, 63K and MMS profiles have independent working disks. Check `CONFIG /SHOW` and `STAT MEM DETAIL` before running the SDK examples. Read MMS.md for startup recovery, memory limits and accounting.

For RomWBW use the ordinary Slices or Standalone package unless deliberately testing MMS. The separate MMS variants are for disposable RCZ80_std 3.6.0 emulator media only. MD0 remains unclaimed at boot. Explicit activation destroys RAM disk contents. Do not use a real card to experiment. The manual 62K layout runs without MMS.

## Returning to the command prompt

In earlier Banked versions, a program that redirected console output could leave the prompt invisible even after restoring the IOBYTE at `0003h` and jumping to `0000h`. Banked 1.2 reads the restored byte on a normal warm return. The reader, punch and list settings carry forward. The interactive prompt uses CRT even if the program left its console output disabled. Applications can still change devices while they run.

## Disk integrity and compatibility

**Deliberate differences from actual CP/M 2.2** include refusing writes through a stale file control block with status 03h and preventing a failed write from being reported as successful through the historical Ignore path. Reopen the file and check the result before retrying. The system cannot recover previously lost writes. Reset the drive before replacing its media and discard old file control blocks.

Missing extents and unmapped records now return distinct statuses. Read-only file operations follow the documented error path. Failure to activate XSUB cancels the submitted job. The native installer withdraws the boot record during replacement. If an upgrade is interrupted, restore a verified whole-card backup before retrying. Never reconstruct the boot record alone. This is not an atomic upgrade.


Use the **Slices** package to add Banked to a RomWBW Combo system. Read
README.txt before choosing HD1K or HD512. The two layouts are different.
A complete backup is essential. The **Standalone** package replaces an
entire disk with sixteen HD512 slices. Use a spare device for that image.
Neither package includes firmware. The RC2014 tests use emulation with
RomWBW 3.6.0. Physical hardware has not been qualified.

## cpmsim on macOS

Extract the cpmsim ZIP into a new writable directory. Install the Apple
Command Line Tools and Python 3. In an 80 by 24 terminal run
`shasum -a 256 -c SHA256SUMS` before first use, then `sh Start.command`.
The launcher builds the supplied simulator source on first use. Return
boots the 63 KiB system. Use `sh Start.command 62` for 62 KiB. The three
profiles use state/63, state/62 and state/mms respectively. Use EXIT
to halt before copying a disk. The simulator uses local files for AUX
and needs no cpmrecv helper. Never overwrite an earlier kit.
The new linear system disk differs from the old floppy sets. To transfer
files, copy a backed-up ordinary CP/M image into the selected profile's
disks/images directory. Choose its exact format with CONFIG, mount the
copy read-only and use PIP to copy wanted files. Keep the new system
files. Do not run the RomWBW installer on cpmsim disks.

### Image filenames on both platforms

Use a raw sector image with the geometry selected in CONFIG. MOUNT
requires the full filename including .DSK, .IMG or .RAW. An extension
does not establish the format. Flux captures and whole-device images
need conversion or extraction before mounting as individual volumes.

Creating WORK with `--create` on the Mac or `DUP /CREATE` on RomWBW
creates WORK.DSK. Specify WORK.IMG or WORK.RAW to use that exact name.
MOUNT never guesses, even when only one matching file exists.

### Writable virtual floppies

Host images open read-only by default. From the extracted kit folder
in macOS Terminal, run `sh Start.command 63 --create WORK` to create
an empty IBM 3740 disk in state/63/disks/images. Existing files are
never replaced. For another profile substitute 62 or mms for 63. The profiles
have separate image folders. Use uppercase 8.3 names with letters,
digits, underscores or hyphens.

At the CP/M prompt, with B: set to IBM3740, run each command separately.

```text
MOUNT B: WORK.DSK
CONFIG /SHOW
PIP B:=A:BANKED.TXT
DIR B:
MOUNT B: /U
```

After EXIT, use `sh Start.command 63 --write WORK.DSK` to allow writes
to that one existing image for another session. Back up valuable files
first. The /RO option on MOUNT still forces read-only access. CONFIG /SHOW
reports R/O or R/W for mounted images. Use HELP DUP for verification and
formatting. A new image is already blank. DUP /CREATE is for RomWBW FAT
hosts. The cpmsim launcher creates the file on the Mac.

## First checks

Run VER /V, STAT MEM, CONFIG /SHOW and DIR A:. Run BIG on cpmsim or on
a 63 KiB RomWBW boot. For a 62 KiB RomWBW boot run MAX62. For a normal
application test try HELP CONFIG and press Q to exit. The TPA sizes
are 64,512 and 63,488 bytes respectively. Applications that inspect
private firmware or require an ordinary BDOS function 27 bitmap may
need adaptation. On large disks HL can be zero with free blocks in DE.

## Using removable storage

On RomWBW run MOUNT /HOSTS. Choose a reported volume and browse it with
MOUNT /DIR USB0:/SIGM/ (substitute your host and path). Configure a
matching drive via CONFIG. For an IBM 3740 image on D: try
MOUNT D: USB0:/SIGM/SIGMV104.DSK followed by DIR D:. Close files and
run MOUNT D: /U before swapping media or using FAT.COM on the host.
Never let two filesystems write the same backing image concurrently.

Banked mounts CP/M images on FAT12, FAT16 and FAT32, including fragmented
images. Use short names. Creating a new image requires contiguous free
space. HELP DUP explains creation, verification and destructive formatting.
Quick initialization leaves unused contents in place. It is unsuitable
for secure erasure. Formatting a CP/M image does not create a FAT volume.
Keep backups. A failed write or power loss can require host filesystem
repair. Native FAT formatting, hot swaps, GPT and extended partitions
are outside this release.
