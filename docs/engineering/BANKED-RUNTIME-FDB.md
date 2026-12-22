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

## Catalogue and driver limits

Both images ship the same 8,832-byte BFDB v1 file, SHA-256
`40bd2042178fe34f51183cc44824645cc97b585f9cce2d7c38794bcdfc771b9d`.
It combines the all-media FDF set with the IBM3740 bootstrap floppy.
The shipped file has 113 entries. The virtual drivers accept 83 floppies
and four linear formats, then filter against device capabilities. Native
slices require the boot HD512 geometry. Two built-in definitions let
cold boot establish defaults before file access is possible.

The transient shares the v1 reader with the disk utilities. It checks
the header, bounds, pool, CRC and duplicate IDs. It builds up to 128
usable rows in A000h–DFFFh. The reader workspace at 4000h–7F7Fh must
hold both the file and its validation bitmap. Only the selected row is
copied to the loader bank. The guest translates floppy sector IDs into
128-byte record positions, generates quick-format masks and interprets
the linear sector count in extension 84h. MOUNT and RomWBW DUP consume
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
checks each of the 87 guest-generated rows against the host FDF converter.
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
python3 -B tools/check_banked_volume_fdb.py "$L/linear" "$L/rom"
python3 -B tools/check_banked_usb.py "$L/rom" --persistence
python3 -B tools/check_banked_usb.py "$L/rom" --runtime
python3 -B tools/check_banked_usb.py "$L/rom" --exchange
python3 -B tools/check_banked_large_usb.py "$L/rom" --test "$L/rom/Banked-USB.img"
```

All checks above passed. The cpmsim nine-archive regression also passed
with 2,523 files, read-only enforcement, mixed-volume switching and the
final-record write on synthetic media. A copy of an existing 1,024-byte
sidecar restored H as Z80HDB. The workbench opened 113 entries and loaded
MMI008 into the editor. The 62 KiB TPA remained available on both platforms.
