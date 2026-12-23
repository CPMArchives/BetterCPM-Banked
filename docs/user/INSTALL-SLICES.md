# Add BetterCP/M Banked to RomWBW

Engineering preview for the RC2014. Keep the original card and a complete
backup. Work with a spare card. The package contains no RomWBW firmware
or other operating systems.

## Standard RomWBW installation

Extract the ZIP and choose the slice matching your disk layout.
The browser installer is optional.

- Modern HD1K uses hd1k_banked.img (8,388,608 bytes).
- Classic HD512 uses hd512_banked.img (8,519,680 bytes).

### Add Banked to a stock Combo image

For an unmodified six-slice RomWBW 3.6.0 Combo image, append Banked
as slice 6. Run only the line matching your layout in a folder with
both input files. Choose an unused output filename.

macOS or Linux

    cat hd1k_combo.img hd1k_banked.img > my-hd1k.img
    cat hd512_combo.img hd512_banked.img > my-hd512.img

Windows Command Prompt

    copy /b hd1k_combo.img+hd1k_banked.img my-hd1k.img
    copy /b hd512_combo.img+hd512_banked.img my-hd512.img

### Install in an existing layout

Use your usual RomWBW slice-writing tool to place the matching raw
slice in a verified unused slot on a backup copy. Record its number.
See “Writing Hard Disk Slices” in the RomWBW User Guide for HD1K
partition-relative and whole-device offsets.

https://wwarthen.github.io/RomWBW/UserGuide/

Never append to a full disk backup or flash a single slice as a whole
disk. If you want help finding a blank slot, use the optional method below.

## Optional offline installer

1. Extract the ZIP. Open Install-Banked.html in a current browser. The
   installer works offline. No upload, compiler or CP/M tools are needed.
2. Select your uncompressed RomWBW Combo image or a full raw image of
   your existing card. Use a full backup if you want your own files,
   later slices and FAT partition included. A stock Combo image has
   only its original contents.
3. Select a blank slice and download the new disk image. The installer
   reserves slices 0 through 5, accepts only uniformly empty slots
   (00, E5 or FF), and can append a slice to a short Combo image.
   It does not edit your original file or directly write to a device.

## Write and boot the resulting image

1. Use a raw image writer with verification to write the new
   image to a spare card of sufficient capacity. Flashing destroys the
   destination layout. Cancel any requests to initialize or format it.
2. Boot from the card. Enter the disk unit and slice number at the
   RomWBW prompt. For example, 2.6 selects unit 2, slice 6. Use the
   actual unit on your machine. Press Return for automatic TPA selection.
   To return to the previous system, reboot and choose its original slice.

Run STAT MEM and DIR A:. Use BIG on the 63 KiB profile or MAX62 on the
62 KiB profile. The selector offers 6 for the portable fallback on RC2014.

## Working with the other systems

At the RomWBW boot prompt enter `S` to list the bootable slices. For
example, `2.6` selects Banked when installed after the six stock systems
on IDE0. With no saved assignments the boot slice becomes A: and the
other bootable slices among the first eight appear from D: onward.
On this Combo, D: through I: correspond to CP/M 2.2, ZSDOS, NZ-COM,
CP/M 3, ZPM3 and Word Processing. These are live, writable filesystems.
Use `DIR D:ASSIGN.COM` for a first read test. Run Banked's own utilities
from A: and avoid running another system's configuration programs.

```text
ASSIGN
ASSIGN /L
ASSIGN D:
CONFIG /SHOW
```

`ASSIGN /L` lists eligible units and their slice ranges. For example,
`IDE0:0-63` means 64 addressable slices. A slice can still be blank or
unformatted. Mapping one does not create a filesystem. In CONFIG choose
C, pick a physical device, then A and N. Enter the HBIOS unit number
from `ASSIGN /L`, followed by the slice number. Use + to select a letter
and compatible format if required. Apply with S.

For example, on a disposable copy, move CP/M 2.2 from D: to L: and back.

```text
ASSIGN D:=,L:=IDE0:0
DIR L:ASSIGN.COM
ASSIGN L:=
CONFIG /SET D IDE0 0
```

`ASSIGN D:=E:` swaps the two drive letters. `ASSIGN M:=MD0:` selects
the supported RAM disk. Close files and change to A: first. The system
protects the boot device, rejects duplicate writable mappings and checks
device capacity. Comma lists run left to right. Earlier successful
changes remain active if a later operation fails. Review the result
with `CONFIG /SHOW`. Run `CONFIG /SAVE` only to retain the assignments
after reboot. Use MOUNT for image files.

Use `REBOOT /C` to return to the RomWBW boot loader. `REBOOT /W` requests
the firmware's warm reboot. Both restart the machine in the RCZ80_std
emulator. Close files first and save anything important on the RAM disk.

## Use the RomWBW ROM disk

On RCZ80_std, `ASSIGN /L` shows MD1 when the firmware provides the
384 KiB ROM disk. Choose a free drive letter. For example, from A:

```text
ASSIGN C:=MD1:
DIR C:
C:FAT DIR 4:/
```

The last command assumes the HBIOS device inventory identifies unit 4
as a card containing a FAT filesystem. Check the unit number first.
`CONFIG /SET C ROM` makes the same assignment. In CONFIG's device
editor choose A, then O for ROM disk, and select ROM384 for the
logical drive. Use `CONFIG /SAVE` to retain it. Remove the mapping
with `ASSIGN C:=`. Only one letter can own MD1 at a time.

FAT.COM handles individual files on FAT media. It uses numeric HBIOS
units, including for access to a FAT volume on a disk with CP/M slices.
Banked's MOUNT and DUP commands operate on CP/M disk images on FAT16 or FAT32
media. For example, `MOUNT /DIR SD0:/SIGM/` lists images. A file
copied by FAT.COM remains a file until mounted.

Existing floppy and hard disk images can be fragmented. Mount them as
usual. MOUNT checks the entire FAT chain, so large or heavily fragmented
images can take longer to mount. DUP /CREATE still requires one
contiguous run of free space for a new image.

**Before changing a FAT volume with FAT.COM, unmount every image
backed by that volume.** Use `MOUNT D: /U` for each affected drive.
FAT.COM accesses firmware directly and cannot see Banked's mounted
image state. Never use FAT FORMAT on a system disk or a disk with data
you intend to keep. Some ROM utilities depend on the stock CP/M BIOS.
Continue to use the Banked copies of ASSIGN and CONFIG on A:.

## Preview limits

Standard HD1K expects a type 2E partition at sector 2048 with 1048576
sectors. Classic HD512 starts at sector zero. The installer checks for
a standard MBR and boot signatures in slices 0 and 1. Custom layouts,
emulator IDE headers and partition-only dumps are outside this preview.

The first 16 HBIOS units are scanned at startup. Extra native disks
must match the boot layout. The HD512 secondary disk check requires
a conventional Combo partition table. Up to 64 complete slices per
disk can be selected. ASSIGN implements drive queries, listing, native
assignments, RAM, ROM, swaps and removal. Boot options (/B) and physical
floppies are outside this subset.

## FAT16 and FAT32 on the boot disk

Run `MOUNT /HOSTS` to see which disks have a usable FAT16 or FAT32 volume.
A standard HD1K or HD512 boot disk can hold both the operating systems
and a FAT image collection. The FAT primary partition must follow
all 64 native slices, even if you use only a few. Its earliest start
sector is 1,050,624 on HD1K or 1,064,960 on HD512. Banked checks the
partition table and the FAT boot sector before listing it.

For example, if IDE0 appears in the list and K: is available, try the
following with an existing IBM 3740 image.

```text
MOUNT /DIR IDE0:/SIGM/
CONFIG /SET K HOST IBM3740
MOUNT K: IDE0:/SIGM/SIGMV104.DSK
DIR K:
MOUNT K: /U
```

The standard RomWBW 3.6.0 Combo partition table specifies FAT16.
IDE0 appears only when the partition contains a supported filesystem.
Installing Banked does not create or convert partitions. Banked selects
one volume per device, preferring the first FAT32 entry, otherwise the
first FAT16 entry. A separate FAT16 or FAT32 card also works.

On HD1K the reserved tracks cannot hold the full Banked system. Leave
the read-only system file BANKED.SYS in place. Moving, deleting or
repacking it can prevent boot. Back up the entire slice, including
reserved sectors. Individual file copies do not preserve the loader.

Qualification is in emulation. Test on disposable copies before relying
on the result. No physical RC2014 hardware has been tested.
