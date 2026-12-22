# Runtime disk definitions for Banked

22 December 2026 · cpmsim linear and RomWBW USB engineering profiles

Open **CONFIG → C → Disk drive configuration**. Each device stays
visible even with no letters. Each drive letter has its own row, aligned
with its disk format. Devices shared by multiple letters show their
number, host and capabilities once per page. Native slices and saved
layouts without an exact catalogue match display the format ID.
ENTER continues a long list. Enter a device number, X for FDB.COM or a
blank line to return. Ctrl-C returns one level.

* **A** selects a device type. On virtual floppies, **1** selects sides,
  **2** density and **3** tracks. These limits control the format picker.
  On RomWBW native slices, **1** selects the slice number.
* **+** prompts for a letter and immediately opens the compatible formats
  from DISK.FDB. Choose an existing letter to change its format. Ctrl-C
  in the picker leaves that letter untouched. Comma and period page
  through long lists.
* **−** removes only the chosen letter from the draft. Removing the last
  letter leaves the hardware configured. CONFIG asks before transferring
  a letter from another device at apply time.
* **S** applies this device and its assignments to the session and returns
  to the overview. Ctrl-C discards the draft. **X** asks before discarding
  a draft to launch the workbench, which exits to CP/M.
* A virtual device holds one image at a time. Its aliases allow different
  formats for the same device. Mounting through E makes C offline if both
  share a device. Native slices accept one HD512 assignment.

The same catalogue supplies the picker, CONFIG /FORMATS, /BIND and /SET. CONFIG /SHOW
reports the active definitions, including when the file is inaccessible.

CONFIG reads DISK.FDB in user 0 on the boot device when first needed,
following the device across a drive swap. Start CONFIG again to reload
changes. Eject media before reassigning a format. Apply the new definition
and use CONFIG /SAVE to keep it through a cold boot. Replacing the file
alone cannot reinterpret an already assigned image. Saved assignments
restore from checksummed copies of the exact definitions in use at save
time. Image filenames are transient.

The cpmsim lab keeps its boot image. The RomWBW lab launcher uses a
temporary IDE copy, persists the assignment snapshots and discards other
IDE writes on exit. Keep a separate copy of edited catalogues on that lab.
The RC2014 launcher upgrades legacy .drives files in memory on load.
Old raw IDE images without definition snapshots need reassignment when
moving to this engineering profile.

## RAM disk

Both engineering profiles offer a single volatile 256 KiB RAM disk.
Choose a spare nonboot device in CONFIG → C, press A then R, and use
**+** to select a letter and the RAM256 format. Remove any extra
letters with **−** before applying with S. The disk is online immediately.
The command below uses device 12 and replaces its ordinary M assignment
on a default system. Check CONFIG /DEVICES first on a customized system.

```text
CONFIG /SET M RAM
DIR M:
PIP M:=A:BIG.COM[OV]
M:BIG
CONFIG /SAVE
```

Saving is optional. It preserves the device and drive assignment.
Copy any files you want to keep to persistent storage before exiting.
A warm boot, drive swap or reassignment in the same session keeps the
data. To move M to an unused P without changing the device, use
CONFIG /SWAP M P. Removing a letter leaves its device configured.
Use CONFIG /BIND P 12 RAM256 to reattach an unassigned device 12.
Only one physical device can own the RAM disk, with one letter at a time.

RAM256 in DISK.FDB describes 512 sectors of 512 bytes, 32 tracks of 64
CP/M records, 128 allocation blocks of 2 KiB and 256 directory entries.
Four blocks hold the directory, leaving 248 KiB for files. The loader
checks its physical limits against a reference generated from the same
FDF. The shared driver handles assignment, replay and bounded sector
translation. DUP operates on RAM directly. MOUNT takes images only.

* **cpmsim linear** requests 12 private banks at startup. The common gate
  transfers sectors between the active bank and banks 4–11. Cold boot
  fills those eight banks with E5h. No simulator patch is required.
* **RomWBW USB** checks disk unit 0 for MD0 RAM attributes and exact
  capacity before offering R. It uses the firmware disk calls and leaves
  application banks alone. Other capacities and unit layouts are unsupported.
  The first committed assignment (including saved replay) reads the
  directory. Each entry must begin with E5h or a value from 0 through 33.
  A uniform zero or FFh directory, or at least 192 invalid entries out of
  256, is treated as uninitialized RAM. The driver fills just the 8 KiB
  directory with E5h. Fewer invalid entries cause refusal. This heuristic
  can erase a severely damaged directory. A valid directory survives a
  loader restart if the hardware retains RAM. Emulator exit loses RAM.

## Formatting and checking media

Run DUP for the menu, or use these commands on an assigned RAM disk or
mounted virtual image. Check CONFIG /SHOW first. The example uses M.

```text
DUP /VERIFY M:
DUP /FORMAT M:
DUP /FORMAT M: /FULL
```

* **Verify** (also /CHECK) reads all 512-byte sectors in order, including
  reserved tracks and any partial last sector. It works on read-only
  images. It stops at the first read error and prints the zero-based
  image sector in hexadecimal. Readability alone cannot establish file
  contents or filesystem consistency.
* **Quick format** is the default. It erases the CP/M directory. File
  data outside the directory and reserved tracks remain on the medium.
  Directory masks follow the selected floppy sector order.
* **Full format** fills every byte of the volume with E5h, including
  reserved tracks. Both formats require Y and compare every changed
  sector against a fresh read. A failure can leave a partially formatted
  disk. Scans and full fills print one dot per 2 MiB. Large volumes
  can take considerable time.

The menu offers Q and F under A and verification under C. Format
refuses the current drive and aliases, write protection, inactive
media, native slices and pinned devices. The system disk stays protected
after a letter swap. On cpmsim, the host must explicitly allow writing
the named image. The normal launcher clears that permission. USB
/CREATE remains exclusive to the RomWBW profile.

Both profiles use the same DUP transient sector loop. Private BDOS
181/49 operation 23 checks the active owner and returns its format,
description and alias mask. Operations 25 and 27 resolve one read or
write against the live binding and exact byte length. The loader uses
the existing banked sector map. DUP preserves bytes beyond EOF when a
floppy ends midway through a USB sector. No additional common RAM is
allocated. CONFIG and MOUNT use the same guards as before.

## Catalogue and driver limits

Both images ship the same 8,960-byte BFDB v1 file, SHA-256
`5839f88a759657ccc08e70e8959091dcb054d858d61bc3ef5e805acbb048ad76`.
It combines the all-media FDF set with IBM3740 and RAM256.
The shipped file has 114 entries. The virtual image drivers accept 83 floppies
and four linear formats, then filter against device capabilities. Native
slices require the boot HD512 geometry. Two built-in definitions let
cold boot establish defaults before file access is possible.

The transient shares the v1 reader with the disk utilities. It checks
the header, bounds, pool, CRC and duplicate IDs. It builds up to 128
usable rows in A000h–DFFFh. The reader workspace at 4000h–7F7Fh must
hold both the file and its validation bitmap. Only the selected row is
copied to the loader bank. The guest translates floppy sector IDs into
128-byte record positions, generates quick-format masks and interprets
the linear sector count in extension 84h. MOUNT and DUP consume
the assigned layout. Device limits still apply, including uniform surface
tracks, up to 40 records per floppy track and the existing wide BDOS
geometry for 512 MiB. File length alone cannot identify a format.

The workbench preserves linear records in binary catalogues. Its editor
and FDF text conversion remain floppy-only. Use the host compiler to
create or change linear definitions. The first command regenerates the
shipped file. The second compiles a complete custom FDF v1 input. It
includes only entries present in that input. Keep the bootstrap IDs in
a replacement catalogue to expose them in CONFIG.

```sh
cd "/Users/nathanael/Documents/ChatGPT/BetterCPM (Banked)/Banked"
python3 -B tools/build_fdf_catalog.py --volumes --output /tmp/stock/DISK.FDB
python3 -B tools/build_fdf_catalog.py --source /tmp/custom/DISK.FDF --output /tmp/custom/DISK.FDB
```

## Verification

The runtime test takes fresh boot images and a mixed USB seed containing
the Z80HD test image. It runs entirely on copies. The cpmsim menu check adds two aliases, declines a transfer, then confirms
the replacement, checks column alignment and pages through 15 letters on
one device. The cpmsim comparison
checks each of the 88 guest-generated rows against the host FDF converter.
On both systems it replaces only DISK.FDB, reorders the records, changes
two IDs and the floppy sector permutation, checks class rejection, reads
a mounted image, saves and cold-boots. A bad CRC must prevent reassignment
without damaging the saved map. BIG must still execute a 63,488-byte COM.

```sh
cd "/Users/nathanael/Documents/ChatGPT/BetterCPM (Banked)/Banked"
L=$(mktemp -d /tmp/banked-fdb.XXXXXX)
K=/tmp/b103final/BetterCPM-Banked-1.0.3
mkdir "$L/rom" "$L/linear"
cp ../PlatformLab/RC2014/{rc2014-usb,RCZ80_std.rom} "$L/rom/"
cp -R ../PlatformLab/RC2014/SIGM "$L/rom/"
cp ../PlatformLab/Banked-linear/cpmsim "$L/linear/"
python3 -B tools/build_banked_linear.py "$K" "$L/linear/disks/drivea.dsk"
python3 -B tools/check_banked_usb.py "$L/rom" --build "$K"
python3 -B tools/check_banked_large_usb.py "$L/rom" --seed "$L/rom/Banked-USB.img"
python3 -B tools/check_banked_dup.py "$L/linear" "$L/rom" --large
python3 -B tools/check_banked_create.py "$L/rom"
python3 -B tools/check_banked_create.py "$L/rom" --sizes
python3 -B tools/check_banked_create.py "$L/rom" --large
python3 -B tools/check_banked_ram.py "$L/linear" "$L/rom"
python3 -B tools/check_banked_volume_fdb.py "$L/linear" "$L/rom"
python3 -B tools/check_banked_usb.py "$L/rom" --persistence
python3 -B tools/check_banked_usb.py "$L/rom" --runtime
python3 -B tools/check_banked_usb.py "$L/rom" --exchange
python3 -B tools/check_banked_large_usb.py "$L/rom" --test "$L/rom/Banked-USB.img"
```

The RAM test uses disposable disks. It checks the editor, duplicate and
incompatible assignments, four verified 62 KiB copies filling all 248 KiB,
execution from each file, letter swaps, rebinding, saved replay and an
empty disk after a fresh emulator start. Both emulators passed.
Physical RC2014 hardware remains untested.

With RAM support compiled in, the cpmsim nine-archive regression passed
with 2,523 files, read-only enforcement, mixed-volume switching and the
final-record write on synthetic media. A modified RAM256 directory size
was rejected by both the editor and command line on cpmsim. RomWBW
passed USB exchange and saved-map recovery. The workbench opened 114
entries. On the mixed USB image PIP copied Z2CON.WS from SIG/M 104
to RAM, then BIG ran from the same RAM disk.


The DUP tests passed on both emulators, including full and quick RAM
formats and IBM3740 checks. The USB test forced FAT fragmentation and
checked padding past EOF. The cpmsim test checked all 512 MiB against
E5h after full format, then truncated the last byte on a disposable
copy. VERIFY reported sector 0FFFFFh. The USB creation suite checked
quick format through 512 MiB and full format through Z80HD (4 MiB).
A full 512 MiB USB erase was not timed or qualified.
