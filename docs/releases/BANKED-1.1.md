# BetterCP/M Banked 1.1 RC3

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
boots the 63 KiB system. Use `sh Start.command 62` for 62 KiB. The two
profiles have separate working disks in state/63 and state/62. Use EXIT
to halt before copying a disk. The simulator uses local files for AUX
and needs no cpmrecv helper. Never overwrite the original 1.0.x kit.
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
never replaced. For the other profile substitute 62 for 63. The profiles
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
