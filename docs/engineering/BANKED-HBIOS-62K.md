# Running Banked with a 62 KiB TPA under RomWBW

The Banked 1.0.3 engineering build ran a 63,488-byte transient from disk
under the Apple Silicon romwbw_emu 1.51 host with RomWBW 3.5.1 emu_avw.
The emulator runs Z80 code and implements hardware services on the host.
This establishes feasibility for this configuration. Physical hardware,
including the Easy Z80, still needs independent qualification.

## Results

Two cold boots each ran BIG.COM twice, rejected the 497-record OVER.COM,
reported NDR 2.0 and 62K in RSX LIST, and returned to the ROOT prompt.
STAT MEM showed the proxy reservation. PIP copied two full 128-byte
records on the first boot. TYPE retrieved the file on both boots and host
extraction verified both records byte for byte. The system area and data
outside the intended writes stayed unchanged.
[Command checks and hashes](evidence/banked-hbios-62k/result.json)

## Memory budget

| Address | Bytes | Purpose |
| --- | ---: | --- |
| 0100–F8FF | 63,488 | Transient, crossing the 8000h split |
| F900–FDA9 | 1,194 | Banked common code and data |
| FDAA–FDC9 | 32 | Entry guard and stack |
| FDCA–FDF4 | 43 | Free after installation in the native build, reserved for the volume gateway and stack in the USB build |
| FDF5–FDFF | 11 | Bank translation routines |
| FE00–FFFF | 512 | Reserved for the HBIOS proxy |

The loader checks the current bank against SYSGET BNKINFO and requests
the application range from SYSGET APPBNKS. It requires at least three
32 KiB banks above the BIOS and below the buffer, auxiliary and user banks.
It uses the first three for the system, transient and resident services.
The loader binds the first bank ID into two common routines before changing
banks. FDF5h reads the current bank at FFE0h and subtracts the base.
FDFBh adds the base and jumps to FFF3h, retaining the caller's return
address. Disk transfers use the current physical bank as the DMA owner.
FFF0h provides console and disk services. BASIC leaves room
for private I/O code at 7800h and a sector buffer at 7C00h.

## Reproduce

Use Udo Munk's z80asm 2.1, cpmtools, Python 3 and the unpacked Banked
1.0.3 and Standard 1.3 RomWBW kits. Run from the repository root with a
fresh output directory.

```sh
python3 -B tools/check_banked_hbios_62k.py /path/to/BetterCPM-Banked-1.0.3 /path/to/BetterCPM-1.3-RomWBW/Host /tmp/Banked-HBIOS-run
```

The harness assembles a temporary source tree and saves a clean image,
three console logs and result.json. Tests write to a separate copy.
The release disks remain unchanged.

## Native RomWBW hd512

The boot unit and slice from SYSGET BOOTINFO become A:. On RC2014, B: through P:
use consecutive complete hd512 slices after the boot slice. Boot checks
the configured count, remaining device capacity, 16-drive limit and
8-bit slice limit. The standalone host image requests only A:. Each slice occupies
16,640 sectors of 512 bytes. The first 256 sectors contain the reserved
tracks. The core starts at relative LBA 64. The CP/M allocation area
starts at LBA 256 and spans 8 MiB, including 512 directory slots in the
first four 4 KiB blocks. The 256-byte allocation vector uses 128 more
common bytes than the floppy build. The TPA remains 62 KiB.

The loader checks sector size and the end of the requested slice against
device capacity. It refuses an MBR signature because partitioned hd1k
requires different geometry. The mapper checks the full track and record
before translating to a slice-relative sector. Writes below LBA 256
are blocked. HBIOS receives the full physical sector including slice base.

### Device capabilities and format checks

`CONFIG /SHOW` reports the HBIOS unit and slice for each online letter.
On a stock 16-slice test disk, D maps to HBIOS unit 2, slice 3.
`CONFIG /LOGICAL=D /PHYSICAL=2 /FORMAT=HD512` confirms the current
binding without writing. The same request with MMF046 (Kaypro) fails.
Image-backed D has its own fixed geometry. MOUNT retains ownership of
the read-only IBM 3740 image selection. Use the [floppy profile](BANKED-FLOPPY-ALIASES.md)
for flexible floppy aliases.

Function 181 subfunction 3 returns the device kind in byte 75 of an
online binding. Kind 1 is a configurable cpmsim floppy, 2 is native
hd512, 3 is the MMI008 image and 4 is the read-only IBM image.
For HBIOS the actual unit and slice are bytes 76 and 77. For an archive
the slice field identifies the logical slot's underlying native slice,
not the archive's storage address. Check for an offline binding first.

Subfunction 43h checks a proposed assignment without applying it.
Subfunction 4 independently repeats validation. The native backend only
acknowledges the current unit and the six-byte ID `HD512 ` (space padded).
It refuses an offline target, different format, image or unit. Subfunction
5 cannot format a slice. DUP refuses native drives before its floppy
track loop. Neither protection stops ordinary file writes or a program
deliberately issuing raw writes to the writable data area. There is no
native directory initialization command in this build.

The [capability checks and image hashes](evidence/banked-hbios-62k/capabilities.json)
cover the host emulator and stock RC2014. The test compares the complete
disk before and after CONFIG, DUP and direct Function 181 requests on every
online drive, before deliberately writing the last records. The seven-bank
RC2014 profile also passed 24 checks with slice 4 as A. The earlier 23-check
results below describe the original bank-count study.

### Slice boundary checks

The stock RC2014 boots slice 0. Its 130 MiB ATA disk contains sixteen
8 MiB allocation areas plus 128 KiB reserved per slice. The mapper adds
the slot offset with carry into the upper LBA word. Bank 0 holds the
selectors and disk definitions. All drives use the same active allocation
vector. EDGE.COM writes a distinct final record on every drive from A:
through P: with the same filename and block number. The host compares
all fifteen data slices byte for byte after a second cold boot.
The seven-bank test selects 2.4 and
checks the entire prefix and following slice for stray writes. The host
emulator moves the disk from unit 3 to unit 2 and checks the decoy disk.
The test copy adds EDGE.COM and a one-block LAST.DAT in directory slot
511. EDGE reads and rewrites record 65,535 in block 2047. Host checks
verify the changed record and the other 31 records in that block.
The clean image omits both test files. To independently check it, use
the RomWBW 3.6.0 Source/Images/diskdefs in the current directory.

```sh
fsck.cpm -n -f wbw_hd512 Banked-HBIOS.img
cpmls -f wbw_hd512 Banked-HBIOS.img
```

## Limits and next hardware test

The engineering build imports the 800 KiB distribution files, replaces
STAT, INFO and BANKED.TXT, adds BIG and OVER and omits cpmsim's EXIT.
Keep this build on disposable media. Partitioned hd1k,
configuration saves, ANSI and general interrupt safety remain unqualified.

Before using a physical board, capture the ROM version and boot inventory,
check bank IDs, split, proxy, stack and disk unit, and adapt the loader to
the actual allocation. Repeat the boundary and persistence tests on
disposable media, then test interrupt handling and real device timing.

## RC2014 with stock RomWBW firmware

The second test uses [EmulatorKit](https://github.com/EtchedPixels/EmulatorKit/tree/b145b9003d94af73f92cca7f73c0ab1c6be6951d)
and Binary/RCZ80_std.rom from the [RomWBW 3.6.0 package](https://github.com/wwarthen/RomWBW/releases/tag/v3.6.0).
The unmodified ROM reports an RCBus Z80 at 7.372 MHz with 512 KiB each of
ROM and RAM, a Z2 MMU, IM1, an ACIA at 80h and IDE at 10h. Fast mode
runs without real-time pacing. This is the standard RC2014 configuration.
The Easy Z80 uses different peripherals and needs its own qualification.

Pass both extra options to the build command above to run both suites.

```sh
python3 -B tools/check_banked_hbios_62k.py "$KIT" "$HOST" "$OUT" \
  --rc2014 "$EMULATORKIT/rc2014" --rc-rom "$ROMWBW/Binary/RCZ80_std.rom"
```

The RC2014 suite checks ROM verification, ACIA detection and IDE capacity
before selecting disk 2 at the firmware menu. It repeats the same 24
checks across three boots of IDE0. The two-sector EmulatorKit header precedes
the boot slice and fifteen blank data slices. Do not write the .ide container to hardware.
The header, reserved tracks and data slice boundaries are checked after the test.

Place the rc2014 executable and RCZ80_std.rom alongside the generated
Run-Banked-RC2014.command, sigm_media.py and Banked-RC2014.ide. Launch the command, type
2 at the firmware menu and press Return. Ctrl-\\ exits. Each launch uses a
temporary disk. Only the qualification harness carries writes across boots.

### Removable image experiments

At A0> run `MOUNT /L` to see the live drive formats. Normal sessions
have sixteen native drives. The following launcher options replace D:
for the duration of the disposable session. Python 3 is needed to prepare
these copies. Keep the originals outside the temporary session.

* `./Run-Banked-RC2014.command --mmi008 DATA.DSK` copies an 819,200-byte
  Montezuma Micro data image into D: after the reserved tracks. The
  MMI008 mapping uses the FDF sector order. The remaining 7,392 KiB of
  the allocation area is unused. Test writes affect the session only.
* `./Run-Banked-RC2014.command --sigm /path/to/DSK` prepares a read-only
  library of raw IBM 3740 images named SIGMV001.DSK through SIGMV999.DSK.
  The launcher accepts a single file too. Select 2 at the firmware menu.
  D: starts offline. At A0> try the following with volumes 104 and 105.

```text
MOUNT D: 104
DIR D:
TYPE D:-CATALOG.104
PIP P:CAT104.TXT=D:-CATALOG.104[O]
MOUNT D: /U
MOUNT D: 105
TYPE D:-CATALOG.105
TYPE P:CAT104.TXT
```

A new number can replace the previous one directly. Leave D: before
switching. MOUNT resets D: through BDOS 37 and asks the private HBIOS
adapter via function 181, B=49h, to select a present image or eject.
An unavailable number leaves the previous assignment intact. Use only
at an idle prompt with no outstanding file references. There is no
general open-file or suspended-task protection in this experiment.

The launcher indexes filenames once. It copies raw files into numbered
256 KiB slots after the sixteen native slices in the temporary IDE image.
The 128-byte presence bitmap lives at 7B80h in private RAM. Reads map
skewed 128-byte records into 512-byte HBIOS sectors through a staging
buffer. Unwritten tails use E5h padding. Size alone cannot identify a
format. Supply only known IBM 3740 images. The prototype has no FAT
partition parser, folder refresh or arbitrary image-format detection.

Run `python3 -B tools/check_banked_hbios_media.py /path/to/RC2014 /path/to/DSK`
with the RC2014 executable, stock ROM and generated IDE disk in the first
directory and SIG/M 104 and 105 from CPMArchives/SIGM in the second.
This exercises both D: profiles and checks the protected regions.

### Recovery console

Press R during the brief boot prompt or start the launcher with
`--recovery`. The launcher sets a request on a temporary disk copy.
The loader consumes the request in RAM. The installed image stays clean.

On the second boot the test requests recovery, verifies the boot disk
with V, checks the log with L and resumes normal startup with B.
On a third boot a damaged BCST checksum triggers recovery automatically.
The test checks the diagnostic log and uses M to skip STARTUP.SUB,
reach the plain A0> prompt and run the full 62 KiB BIG.COM.
The tests do not measure the manual key window or exercise restart or halt.

### Serial interrupt handling

The initial build printed the prompt but could not receive keystrokes.
The stock ACIA driver fills its receive queue through IM1. Banked starts
with interrupts masked and reuses location 0038h in the private system bank.
The loader copies the firmware's four-byte IM1 dispatch instruction from
the user bank. The private I/O wrapper installs it temporarily, enables
interrupts during the HBIOS call, masks them on return and restores the
original bytes before returning to Banked. The vector is absent on the
host-backed profile. No common RAM was added. Serial input was paced.
Continuous high-speed input, arbitrary interrupt-enabled applications,
physical bus timing and other firmware profiles remain unqualified.

## Interpreting STAT MEM

STAT queries SYSGET MEMINFO (F8F1h) for installed RAM banks and SYSGET
APPBNKS (F8F5h) for the application pool at runtime. The pool size includes
the banks Banked already uses. Both stock ROMs have the same allocation
bytes at 01D8h–01E1h. The roles below follow RomWBW 3.6.0 Source/HBIOS/std.asm.

| Bank IDs | Role |
| --- | --- |
| 80h | HBIOS |
| 81h–88h | RAM disk |
| 89h–8Bh | Banked system, transient and resident services respectively |
| 8Ch | OS buffers, including CP/M 3 |
| 8Dh | Auxiliary OS bank |
| 8Eh | Default user bank and initial disk loader |
| 8Fh | Common upper 32 KiB |

These are firmware assignments. They do not establish continuous occupancy
or permission to reuse an OS bank. The three private banks and common bank
account for the 128 KiB mapped by Banked. The ROM disk is separate.

The USB engineering profile can assign the stock 256 KiB MD0 through
[CONFIG](BANKED-RUNTIME-FDB.md#ram-disk). It uses HBIOS disk I/O for
those eight reserved banks and preserves the 62 KiB TPA.

## Varying the HBIOS application pool

One unchanged Banked image was tested with three RC2014 configurations.
Each successful profile ran 23 checks over three cold boots, including
the 496-record COM, 497-record refusal, STAT MEM with and without paging,
RSX LIST and persistence. The host-backed emulator passed the same checks.

| APP_BNKS | RAM disk | Firmware application IDs | Result |
| ---: | ---: | --- | --- |
| 2 | 288 KiB | 8Ah–8Bh | Refused before loading the system, disk unchanged |
| 3 | 256 KiB | 89h–8Bh | Stock ROM, all three banks used |
| 7 | 128 KiB | 85h–8Bh | System uses 85h–87h, leaving 88h–8Bh outside the core |

The seven-bank build leaves 128 KiB for future clients. STAT MEM reports
the total pool. No extended-memory allocator or task switcher is present.

To repeat the profile tests, extract Source/HBIOS, Source/ver.inc and
Tools/unix/uz80as from the 3.6.0 package. Build uz80as with make in its
directory. Append these options to the RC2014 qualification command.

```sh
--romwbw-tree "$ROMWBW" --uz80as "$ROMWBW/Tools/unix/uz80as/uz80as"
```

The harness reassembles the HBIOS ROM bank with APP_BNKS set after the
standard configuration include. It recalculates the bank checksum and
retains the release loader and ROM disk. The three-bank rebuild must match
the entire stock ROM byte for byte before either alternate profile runs.
Both alternate ROMs are temporary test inputs. No physical board was flashed.

### FAT32 floppy library experiment

Run `./Run-Banked-FAT32.command` from the Banked tree on the lab Mac.
The launcher expects the capability-validation IDE build in the adjacent
PlatformLab/RC2014 directory, z80asm 2.1 and cpmtools. Boot unit 2.
At the idle A0 prompt try the following commands.

```
MOUNT D: /SIGM/SIGMV104.DSK
DIR D:
BIG
PIP P:CHECK.IDX=D:ZCPR2.IDX[O]
MOUNT D: /SIGM/SIGMV105.DSK
TYPE D:-CATALOG.105
MOUNT D: /U
```

Ctrl-\\ exits and discards session changes. For other known raw IBM 3740
images use `--folder /path/to/folder` with 1 to 240 .DSK, .IMG or .RAW files.
Use unique short filenames with one to eight letters, digits, hyphens or
underscores before the extension. The launcher prepares a temporary /SIGM directory once at
startup and fills omitted trailing bytes with E5h. Size alone cannot
establish geometry. Close files and leave D before changing images.

This experiment replaces the numbered archive interface in a disposable
copy only. It reserves D, uses the existing read-only IBM mapping, and
places a 600 MiB FAT32 volume at LBA 41000h after 16 classic slices on
IDE0. There is no MBR. The transient checks a fixed BPB, scans short
directory entries and follows the first FAT. Each path component can
span up to 16 directory clusters. The 32 absolute LBAs for one image
are installed through private 181/49 only after a complete chain ending
in EOC. The transient uses shared TPA at 9000h through 93FFh while
running. The retained 128-byte map replaces the old inventory at
7B80h in bank 0. An ordinary read selects a cluster and sector in that
map, then uses HBIOS. No resident host service resolves paths.

Run `python3 -B tools/check_banked_fat32.py ../PlatformLab/RC2014`
for the two-volume regression. The fixture alternates clusters across
the 65536 boundary and places filenames beyond the first directory
sector. The test checks BIG with D mounted, missing-file preservation,
replacement, format refusal, ejection, the entire FAT volume against
its initial bytes and a 12,288-byte PIP copy from volume 104 against
independently unskewed source records. This is a trusted-media demo.
Partition discovery, other cluster sizes, USB hardware, writable images,
multiple active images and open-file protection remain unqualified.

### Independent USB0 read/write experiment

On the lab Mac launch `Run-Banked-USB.command` and boot unit 2.
RomWBW RCZ80_std 3.6.0 enumerates IDE0 as unit 2 and CHUSB0 as
unit 5. The new emulator implements the CH375 host disk commands used
by the stock CHUSB driver at 3Eh/3Fh, including eight 64-byte packets
per sector. Its only storage abstraction is a separate sector image
named by RC2014_USB0. No USB device, bus traffic or physical timing was
tested. The normal emulator, boot image and source DSKs stay unchanged.

On first launch the script seeds PlatformLab/RC2014/Banked-USB.img
with copies of the two SIG/M disks and an empty WORK.DSK. Subsequent
sessions reuse this writable USB image. The IDE boot disk is a fresh
session copy each time. Only the two CONFIG map sectors carry over.
Use only disposable data. To seed another
volume, pass `--usb NEW.img --folder DIRECTORY` with up to 239 supported
raw images using simple short names. The folder is imported once.

### Discover FAT12, FAT16 and FAT32 image libraries

Run `MOUNT /HOSTS` before choosing an image. On the two-device RC2014
lab, HD04 is SD0 and HD05 is USB0. HDnn identifies an HBIOS unit in
decimal. CONFIG device numbers and CP/M drive letters are independent
of those unit numbers. Use the displayed names for this boot.

```text
MOUNT /HOSTS
MOUNT /DIR USB0:/SIGM/
MOUNT D: USB0:/SIGM/SIGMV104.DSK
DUP /CREATE E: SD0:/NEW.DSK
MOUNT E: SD0:/NEW.DSK
CONFIG /SHOW
PIP E:=D:ZCPR2.IDX[OV]
DIR E:
BIG
MOUNT E: /U
MOUNT D: /U
```

Use a fresh disposable card for the example. On a second run, skip
creation if NEW.DSK already exists. The launcher accepts
`--sd /absolute/path/card.img` alongside the USB library. Rebuild the
lab emulator with the script below. Its SDSC model reports the backing
file size in 256 KiB increments up to 1 GiB. The launcher locks both
images during a session. Keep media attached until all images have
been ejected and the emulator has exited.

Private operation 29 checks units 00–15 against the HBIOS disk count,
then asks for disk attributes and capacity.
Only hard-disk class devices with 512-byte sectors are eligible.
Every accepted unit has an HDnn name. Recognized USB, SD and IDE
devices with single-digit IDs also have short names. Probing reads
the first FAT32 primary partition (0Bh or 0Ch), otherwise the first
FAT16 partition (04h, 06h or 0Eh), then the first FAT12 partition (01h). Standalone data devices may use
a FAT boot sector at LBA zero. A rejected partition
ends that unit's probe.
The BPB hidden-sector count must agree with the start LBA.

On the dual-TPA RomWBW build, a boot host must agree with the HBIOS
boot inventory and have a boot slice in 0–63. The cold inventory must
recognize all 64 native slices. Native units never take the LBA-zero
FAT path. Only MBR entries 2–4 are considered. The partition must start
at or beyond sector 1,050,624 (HD1K) or 1,064,960 (HD512) and must not
overlap another occupied data partition. The older loader without a
native inventory continues to exclude its boot unit. Keep the media
and partition table stable for the entire session.

The mapper accepts power-of-two cluster sizes from 1 through 64 sectors
(512 bytes through 32 KiB) and two mirrored FATs. FAT12 and FAT16
require at least one reserved sector and a fixed root with a nonzero
multiple of 16 entries. Accept 1–4,078 data clusters for FAT12 and
4,085–65,518 for FAT16 to keep data clusters below reserved link values.
The volume must have enough FAT sectors for every entry including
entries 0 and 1. For FAT12 this is ceil(3 × (clusters + 2) / 1024). The high bit of
the private root descriptor marks a fixed root. Its low word holds
the sector count. Subdirectories use ordinary cluster chains. Each
mounted device retains its link width. FAT32 requires at least eight
reserved sectors and at least 65,525 data clusters. The exclusive end must fit
in 31 bits because HBIOS uses the top bit of the seek address as a flag.
The FAT32 cluster count and the device driver can impose smaller limits.
Existing floppy and hard disk images may be fragmented at any cluster
boundary. No defragmentation or extra command is needed. DUP /CREATE
still needs a contiguous free run for a new image.
FAT32 creation also requires FSInfo at sector 1, the backup boot sector at 6
and backup FSInfo at 7. GPT, extended partitions and hot swapping remain
outside this implementation. Tests use emulated IDE, SD and USB.
See [the dual TPA build](BANKED-TPA63.md) for the removable boot image.

Operations 1 and 21 take volume-relative sectors. The loader keeps
the validated geometry and checks the bounds before installing the
image map. It translates file sectors on demand. Each mounted image
retains its own unit. Normal I/O, DUP and the sector cache use that unit
even after a different volume is probed. Duplicate detection compares
the unit and first cluster, so identical cluster numbers on separate
devices can coexist. These operations are specific to RomWBW. The
cpmsim profile continues to use host files.

### Browse images from the CP/M prompt

`MOUNT /DIR` lists the root of USB0. Follow a folder by typing its path.
The last slash is optional. No drive letter, CONFIG assignment or prior
mount is needed. The command lists subfolders with a slash and <DIR>,
and .DSK, .IMG and .RAW files with exact byte counts in FAT directory
order. MOUNT requires the extension even for a unique name. R/O
indicates the FAT read-only attribute. A listing does not check image
contents, infer a format or guarantee that an image can be mounted.
After 18 rows press Enter to continue or Q to quit.

The browser uses the same FAT12, FAT16 and FAT32 geometry checks, short names and directory
chain walker as MOUNT. It accepts folder components of one to eight
characters without an extension. It skips deleted entries, dot entries,
volume labels and long-name records. The existing limit is 16 clusters
per directory. No host files or active mappings change during a listing.

```text
MOUNT /DIR
MOUNT /DIR USB0:/SIGM/
```

The following example uses the default D and E assignments.

```
MOUNT D: USB0:/SIGM/SIGMV104.DSK
MOUNT E: USB0:/SIGM/WORK.DSK
PIP E:CHECK.IDX=D:ZCPR2.IDX[O]
DIR E:
BIG
MOUNT E: /U
MOUNT D: /U
```

Exit with Ctrl-\\. Relaunch, boot 2, then mount WORK.DSK on D and
run DIR D:. Do not switch with files open. No hot removal or
suspended-task protection is provided.

### Create a blank image without changing mounts

Choose a virtual drive in CONFIG and apply the desired format. An empty
drive works. If E already has an image inserted, that image stays inserted.

```text
CONFIG /SHOW
DUP /CREATE E: USB0:/SIGM/NEW.DSK
MOUNT /DIR USB0:/SIGM/
CONFIG /SHOW
```

After closing any open files, mount the result explicitly when ready.

```text
MOUNT E: USB0:/SIGM/NEW.DSK
DIR E:
```

The letter selects the configured FDF definition. The file size includes
reserved tracks, even when CONFIG rounds two formats to the same capacity.
Quick creation writes E5h only to the CP/M directory records. It creates an
empty filesystem without installing boot code. Use an existing folder or the root,
one to eight letters, digits, underscores or hyphens per name, and an
optional .DSK, .IMG or .RAW suffix. DUP /CREATE supplies .DSK if omitted.
The folder must have a free directory slot. DUP refuses existing
names and never creates folders. It does not save CONFIG changes.

DUP compares both FATs and counts free clusters before writing.
It distinguishes insufficient total capacity from fragmented space.
This first allocator needs one contiguous run even for floppy images.
With 8 KiB clusters a 512 MiB file needs 65,536 clusters. The mixed collection already
contains a 512 MiB file and cannot hold another. Quick creation still
allocates the complete file. For Z80HDB the directory is only 256 KiB.

**Unused bytes can expose old USB data.** Use the following form when
creating a disk for distribution or when every byte should start at E5h.
During a full contiguous fill dots mark 256-cluster boundaries.

```text
DUP /CREATE E: USB0:/SIGM/CLEAN.DSK /FULL
```

### Format an existing virtual disk

Close files, switch away from the target and check the mounted path.
Choose one command. Both destroy the existing file directory. DUP shows
the path and requires Y before writing. The image stays mounted.

```text
DUP /FORMAT E:
DUP /FORMAT E: /FULL
```

Quick format preserves boot tracks and file data outside the directory.
The FDF catalogue supplies the directory span and 128-byte record masks
for interleaved floppy formats. DUP reads, modifies and verifies each
affected sector. Full format overwrites the entire image including boot
tracks. Neither option changes its size or assigned format.

DUP /VERIFY E: reads every sector without changing the image. /CHECK is
an alias. DUP supports the same operations on a configured RAM disk.
Private operation 23 returns the active format and drive aliases.
Operations 25 and 27 resolve individual reads and writes in the loader.
DUP rejects native slices, empty drives, inactive aliases and pinned
devices, checks the current drive and write protection, then resets
affected letters before formatting. Every changed sector is read back.
See [DUP qualification](BANKED-RUNTIME-FDB.md#formatting-and-checking-media).

### FAT12, FAT16 and FAT32 update order

The transient shares MOUNT's BPB checks and cluster calculations. Its
private 181/49h operation 21 writes one selected host sector from 9200h. The
loader excludes the MBR, boot blocks and addresses outside the selected
volume, permitting the two FSInfo sectors. DUP initializes the requested records before
linking clusters. Both FAT copies and, for FAT32, both FSInfo free counts are written
and read back before publishing and verifying the short directory entry.
Current drives, cached file mappings and image ownership are unchanged.
The FAT updates are not power-fail atomic. On interruption during metadata
writes or a verification failure, check the FAT volume before reuse.
Only use disposable copies of the supported, clean FAT12, FAT16 or FAT32 lab layout.

The shared capability is creation of a new host image. Physical-only
backends have no such operation. Standard under cpmsim has a separate
design in its engineering notes, pending host adapter support.

### Runtime CONFIG on the RC2014 USB build

Device numbers 0–15 belong to BetterCP/M. Each device refers to an
HBIOS storage unit when online. Multiple virtual drives can share a
host. HOST and HOSTHD select virtual floppy and hard disk devices
in CONFIG /SET. The legacy USB0 and USBHD spellings still work.
MOUNT selects the storage unit. With no saved map, devices 3 and 4 are
empty virtual drives bound to D and E as IBM3740. The rest
are native IDE0 slices, initially mapped one to one.

* **C — Disk drive configuration** shows physical devices and their
  assignments, one row per letter. Select a device number and use A to
  choose the device type. Use + to assign a letter or change its format
  and - to remove a letter. N selects a native IDE0 slice, V a virtual floppy, H a
  virtual hard disk and U disables the device. Clear letters before
  disabling. S applies the draft. Ctrl-C discards it. See the
  [shared editor instructions](BANKED-RUNTIME-FDB.md) for details.
  CONFIG /SHOW lists active images and offline aliases.
* **S — Save configuration on disk** at the main menu saves the current
  devices and logical assignments together after confirmation. If startup
  settings are pending, save those first and select S again for drives.
  At the prompt, `CONFIG /SAVE` saves the live map without confirmation.
  This profile takes no assignment arguments on /SAVE.
* **X** from the device list or editor starts the FDB workbench. Quit to CP/M.
  The earlier fixed HBIOS profile offers inspection and X only.
* **MOUNT** inserts an image into the device reached through the
  specified letter. Its size must match that letter's format.
  The selected letter becomes active. Other bindings on that
  device remain configured but offline, even for equal-size formats.
  Mounting another image replaces the medium for every alias.
  Ejecting through any alias empties the device. The transient
  resets the whole alias mask with BDOS 37 before changing media.

For example, start from the default configuration. Device 3 can
already accept both the SIG/M format and an 800 KiB Montezuma Micro
disk. This example needs a full MMI008 image named DATA.DSK in the
collection in addition to SIGMV104.DSK.

```
CONFIG /DEVICES
CONFIG /FORMATS
CONFIG /BIND D 3 IBM3740
CONFIG /BIND E 3 MMI008
MOUNT D: USB0:/SIGM/SIGMV104.DSK
DIR D:
CONFIG /SHOW
MOUNT E: USB0:/SIGM/DATA.DSK
DIR E:
CONFIG /SHOW
MOUNT E: /U
```

For a two-drive copy, leave E on device 4 instead. The earlier
`/SET E USB0 MMI008` and `/SET E IDE0 4` shortcuts use the device
number corresponding to the letter and require exclusive use.
`/SET E OFF` removes the binding only. Prefer `/BIND` for explicit
assignments.

The private BDOS adapter pins a device after a successful public
Open or Make. A pin prevents media changes and reconfiguration
through any alias until the next COM starts. This conservative
lifetime covers copied FCBs and survives Close. The current drive
also blocks MOUNT through all aliases. The protection covers the
single running transient. There is no suspended-session registry.

Move away from a letter before changing its binding. Close files and
eject mounted images first. The native boot slice must stay mapped.
For a temporary demonstration, change to C and run `A:CONFIG /SWAP A B`.
The system utilities are now on B. Use explicit B: prefixes until
`B:CONFIG /SWAP A B` restores the original mapping. Search paths,
startup commands and named directories still refer to the same letters.
Avoid editing startup or launching the format workbench while A is
relocated. Saving is refused while A is away from the boot slice.
Cold boot restores the most recent usable save, or the factory map.

### Drive persistence on RC2014 USB

Save after applying changes in C and D. The snapshot covers all sixteen
device types, native slice numbers, virtual floppy capabilities, drive
links (including aliases and unassigned letters) and FDF identifiers.
Mounted filenames, image ownership, FAT addresses, file handles and
allocation caches are excluded. A save does not eject a mounted disk.
After cold boot, use `CONFIG /SHOW` to confirm the map and MOUNT to
insert media. Changes made after the last save are temporary.

The guest writes alternating sectors 41 and 42 relative to the boot
slice on the boot unit, using private function 181/49h operation 19.
Each 512-byte record contains BDM1, an eight-bit generation, sixteen
13-byte rows (type, slice, capability flags, tracks, device index or FFh,
eight-byte FDF ID), a snapshot marker and checksum at bytes 220–222,
reserved padding and a little-endian CRC-16/CCITT
(polynomial 1021h, initial FFFFh). Each write is read back and compared.
Each generation also has four sectors of normalized format definitions,
27–30 for the first and 31–34 for the second. These are written and
verified before committing the map. The loader verifies both checksums,
recreates devices and restores the saved geometry. If the newest generation
fails, the loader tries the older copy before falling back to defaults.
The loader uses 7900h–7CFFh for save and verification buffers in its own
bank. No extra application bank or common memory is required.

The interactive launcher carries 5,120 bytes between IDE sessions next
to each USB image, e.g. `Large-USB.img.drives`. It accepts legacy 1,024-byte
sidecars and reconstructs their definitions from the original profile.
Exit normally with Ctrl-\ so the launcher can copy the changed sectors
back before releasing the USB lock. Killing the launcher may lose the
current session's save. To start with defaults, move the .drives file
aside while the emulator is closed. Other IDE writes remain disposable.

### Mixed floppy and hard disk images

CONFIG reads [DISK.FDB at runtime](BANKED-RUNTIME-FDB.md). The current
drivers admit 83 floppy and four hard disk formats from the supplied
113-entry catalogue. A virtual
hard disk can use any of the four profiles below. A native IDE0 slice still
requires HD512. Format and size checks cannot distinguish every incompatible
filesystem of equal length. Use copies.

| CONFIG ID | Raw image bytes | Layout |
| --- | ---: | --- |
| Z80HD | 4,177,920 | z80pack 4 MB |
| HD1K | 8,388,608 | RomWBW HD1K |
| HD512 | 8,519,680 | RomWBW 8 MiB plus reserved tracks |
| Z80HDB | 536,870,912 | z80pack 512 MiB |

For an extracted z80pack .DSK on macOS, use the cpmtools logical driver.
The installed libdsk raw driver misread the 4 MB layout. These commands
operate on individual images, outside their FAT container.

```sh
cpmls -T logical -f z80pack-hd Z80HD.DSK
cpmls -T logical -f z80pack-hdb Z80HDB.DSK
```

With the separate Large-USB.img collection, boot unit 2. To use menus for F,
choose C, 05, H, Y and return to the main menu. Choose D, F, A, 05, then B,
select Z80HD and apply with S. The following example uses the equivalent
shortcuts on a fresh boot. Each /SET uses the matching device number.

```text
MOUNT D: USB0:/SIGM/SIGMV104.DSK
CONFIG /SET E USB0 MMI008
MOUNT E: USB0:/SIGM/MMI008.DSK
CONFIG /SET F USBHD Z80HD
MOUNT F: USB0:/SIGM/Z80HD.DSK
CONFIG /SET G USBHD HD1K
MOUNT G: USB0:/SIGM/HD1K.DSK
CONFIG /SET H USBHD Z80HDB
MOUNT H: USB0:/SIGM/Z80HDB.DSK
CONFIG /SET I USBHD HD512
MOUNT I: USB0:/SIGM/HD512.DSK
CONFIG /SHOW
TYPE H:README.TXT
DIR H:
BIG
```

Close files and use MOUNT with /U on each mounted drive before quitting.
Use CONFIG /SAVE to retain those assignments. After cold boot repeat
only the MOUNT commands. The USB contents persist independently.

MOUNT validates the exact image length against the selected format and
walks every link before replacing the active mapping. Each cluster must
be in the data range and the final link must be an end marker. The
expected length bounds the walk even for a cycle. Use MOUNT.COM and the
loader from the same build. The map now stores FAT cluster numbers.

Each device has 128 checkpoints. The group size is the smallest power
of two that covers the image in 128 groups or fewer. The top bit marks
the new representation and bit 30 flags an internal discontinuity.
A jump between groups requires no flag. BIOS and DUP resolve contiguous
groups directly. Inside a fragmented group they follow FAT links from
the checkpoint or the last successful position in that group. A backward
seek can cost up to one group walk. A successful mount invalidates the
cursor. The unit, FAT and data addresses, cluster limit and group geometry
occupy 16 bytes per device at 7D80h–7E7Fh in the loader bank.
Bit 7 of byte 1 selects fixed-root media. An exclusive cluster limit
below 4,087 then selects FAT12. For cluster n, read two bytes starting
at floor(3n/2), even across sectors. Take the low 12 bits for an even
cluster and the high 12 bits for an odd cluster. Each byte uses the same
per-device sector reader as FAT16 and FAT32.

During MOUNT and DUP /CREATE the packed FAT12 entries occupy at most
12 sectors in transient memory at A800h–BFFFh. Creation assembles the
new links at C000h–D7FFh. It checks both mirrors against the original
before formatting, rechecks each sector at commit and writes changed
sectors only. Shared nibbles and sector padding survive. As for FAT16,
an interruption between writes can require filesystem repair.

Run `python3 tools/check_banked_fragments.py LAB` on a dual-TPA RC2014
lab with the mixed USB fixture, SIGM directory, RCZ80_std.rom and
rc2014-usb. The test uses disposable copies. It alternates 501 floppy
clusters between distant SD runs, rejects a cyclic replacement, copies
Z2CON.WS to a native slice and checks the full floppy format including
the partial last sector. On USB it separates the last two clusters of
Z80HDB, updates the final record and checks the entire final allocation
block. It undoes the expected writes and compares the resulting digests
with the original digests of both host images.

The 512 MiB image has 8,192 directory slots,
32,768 allocation blocks and 4,194,304 CP/M records. Private loader RAM
at 4000h–4FFFh holds one large allocation vector. A successful login
tags the vector with the logical drive. A visit to a smaller drive leaves
it intact. Reselecting the large drive still reloads its DPH and DPB and
drops the directory record cache. Reuse requires both the matching tag
and a set BDOS login bit. Functions 13 and 37 clear login bits. Selecting
a different large drive invalidates the tag before clearing the vector.
A failed reconstruction never publishes a new tag. Erase forces a rebuild
to release blocks. Binding refresh and COM launch discard the tag.
Direct media writers must still reset the drive before using BDOS again.
For this format the USB BDOS returns HL=0 and a free-block count in DE
on function 27. The supplied DIR uses that count. Legacy utilities that
require a directly readable allocation vector need adaptation. Image
capacity does not change the BDOS limit on individual files.

The USB fixture contains a 600 MiB FAT32 partition at LBA 2048 on
a 601 MiB device. The Z80 reads its geometry from the BPB and walks
fragmented floppy and hard disk chains. The loader bank holds the service
at 2000h, bootstrap rows at 3000h, per-letter definitions at 3100h,
cache routines at 3900h, sixteen 512-byte cluster
maps at 5000h and sixteen 128-byte device descriptors at 7000h.
The logical links at 7800h hold a device number and a pointer to
the format definition. The device pins begin at 7840h. These
addresses are in the loader bank. Bank 0 uses 7B20h for allocation
cache invalidation and 7B22h for the Open/Make hook. Three owner bytes
at 7B24h–7B26h identify the large, current short and previous short
vectors (FFh when invalid). The 62 KiB TPA is unchanged. Ordinary
CP/M writes change files inside existing images. Only DUP /CREATE
allocates FAT12, FAT16 or FAT32 clusters and publishes a new entry. It does not resize
or replace existing images. The duplicate mount check compares first
clusters on a trusted volume. This build does not validate arbitrary or cross-linked
FAT media.

Reproduce with the EmulatorKit checkout containing commit
b145b9003d94af73f92cca7f73c0ab1c6be6951d, a fresh lab directory
containing the stock RCZ80_std.rom and SIGM/SIGMV104.DSK (also SIGMV105.DSK for the mixed test), and the
unpacked Banked 1.0.3 distribution. Use the macOS toolchain described
above plus newfs_msdos and fsck_msdos.

```sh
tools/rc2014/build-usb.sh "$EMULATORKIT" "$LAB/rc2014-usb"
python3 -B tools/check_banked_usb.py "$LAB" --build "$KIT"
python3 -B tools/check_banked_create.py "$LAB"
python3 -B tools/check_banked_create.py "$LAB" --folders
python3 -B tools/check_banked_create.py "$LAB" --sizes
python3 -B tools/check_banked_create.py "$LAB" --large
python3 -B tools/check_banked_usb.py "$LAB" --runtime
# After seeding Banked-USB.img with SIGMV104.DSK through the launcher
python3 -B tools/check_banked_hosts.py "$LAB"
python3 -B tools/check_banked_usb.py "$LAB" --persistence
python3 -B tools/check_banked_usb.py "$LAB" --exchange
python3 -B tools/check_banked_large_usb.py "$LAB" --seed "$LAB/Large-USB.img"
python3 -B tools/check_banked_large_usb.py "$LAB" --browse "$LAB/Large-USB.img"
python3 -B tools/check_banked_large_usb.py "$LAB" --performance "$LAB/Large-USB.img"
python3 -B tools/check_banked_large_usb.py "$LAB" --copies "$LAB/Large-USB.img"
python3 -B tools/check_banked_large_usb.py "$LAB" --test "$LAB/Large-USB.img"
python3 -B tools/check_banked_usb.py "$LAB" --log "$LAB/USB-qualification.log"
```

The two-host test mounts SIG/M 104 at identical LBAs on separate
devices, creates an SD image and compares the copied ZCPR2.IDX with
the original 96 records. It checks both FATs and FSInfo copies, rejects
a partition one sector beyond the SD capacity, checks the prior USB
mount and repeats creation on an unpartitioned 550 MiB card. The final
checks run fsck_msdos read-only and compare the USB digest with its
initial value.

### Large disk performance

Rebuild the emulator as shown above. The optional RC2014_USB_TRACE
environment variable names a new file for accepted USB requests (R/W and
512-byte LBA). The performance test sets it only for its disposable run.
Use a fresh mixed seed. The test independently decodes SIG/M 104, checks
the 96 records copied to H:, then exercises reselection, resets, erase,
free space and BIG.COM. A read of the last directory sector measures
a traversal reaching the end, including ordinary filename searches.
Use the request counts for regression checks. Prompt-to-prompt elapsed
time includes emulated typing and varies with host load.

On an RC2014 emulator with RomWBW 3.6, overwriting an existing copy
of ZCPR2.IDX with `PIP H:=D:ZCPR2.IDX[OV]` produced these results on
two copies of the same lab image. The resulting whole USB images
compared byte for byte equal. A fresh destination has different counts.

| Measurement | Before | With vector reuse |
| --- | ---: | ---: |
| Elapsed seconds | 96.36 | 10.46 |
| USB requests | 55,215 | 5,551 |
| USB write requests | 101 | 101 |
| Reads of the final H: directory sector | 104 | 7 |

A separate run on a fresh mixed seed took 7.28 seconds, with 5,037 USB
requests and six directory tail reads for the same PIP command.
A cold DIR H: still reads all 512 directory sectors twice, once for
allocation and once for listing. No directory index or write-back
cache is involved.

### Copies between HD512 slices

This profile sets CKS to zero on every drive. The unused checksum page
at 5500h–55FFh in Bank 0 holds one additional 256-byte allocation vector.
On drive changes the BDOS exchanges it with the public ALVIEW buffer.
Function 27 therefore keeps its original pointer. A third short drive
evicts the least recently selected short vector. Selecting Z80HDB uses
the separate loader vector. All three tags are discarded on binding
refresh, COM launch or an erase rebuild. Reuse also requires a live
login bit for the requested drive, so a selective reset can invalidate
a hidden vector. No extra common RAM or delayed disk writes are needed.

The --copies test uses a private IDE and a copy of the fresh mixed seed.
A transient marks the final byte of each short vector in memory to verify
alternating selections, selective reset, full reset and eviction. It
resets the disk system before returning. PIP then copies Z2CON.WS from
SIG/M 104 to H: with verification, repeats without verification, and
copies H: to B: to C: with verification. The host extracts both native
copies with cpmcp and compares all 960 records against the independently
decoded IBM 3740 source. The test also runs BIG.COM.

A temporary IDE read counter in EmulatorKit measured 250,948 sector
reads before short-vector reuse and 4,932 afterwards for a verified
120 KiB B: to C: copy (identical generated data, fresh HD512 slices).
Both destination files matched all 122,880 input bytes. These counts
include loading PIP. The emulator ran alongside other tests during
profiling, so their elapsed times are unsuitable for comparison.

With a single emulator running the --copies test, Z2CON.WS took
11.70 s from D: to H: with verification, 10.87 s overwriting H: without
verification, 7.89 s from H: to B: and 7.56 s from B: to C: (both
verified). Creation and replacement involve different directory work.

### Mixed media qualification

The mixed test works on a copy. It uses the last directory slot and block
of Z80HDB, reads and overwrites the final 128 bytes, checks the whole final
block directly on the host and runs the copied programs after a second boot.

The runtime test exercises C and D, creates an SS/SD device, rejects
a Kaypro DS/DD assignment, and binds D and I to device 8. A test
COM on the disposable IDE opens a file on I and attempts to eject
through D. The test then switches formats, checks the copied program,
moves the boot binding, exercises all letters and runs BIG.

The exchange test switches directly between two images on one device,
writes a different COM file on each and checks each directory after
remounting. The USB copy regression compares IDE0 after startup with IDE0 after the USB copy,
then starts a new emulator, remounts the destination on D and copies the
file to native P. A separate FAT reader and IBM record decoder compare
12,288 bytes across all three copies. SHA-256 of CHECK.IDX was
`bcdbbd2994efe50c97da8026b464a0b432eb8ae2da6f224f4785f47ba3e7ac51`.
The entire USB device outside WORK.DSK was unchanged. BIG passed on
both boots. Missing and duplicate mounts preserved the existing mapping.
