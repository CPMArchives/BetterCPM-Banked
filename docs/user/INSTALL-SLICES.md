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

## Preview limits

Standard HD1K expects a type 2E partition at sector 2048 with 1048576
sectors. Classic HD512 starts at sector zero. The installer checks for
a standard MBR and boot signatures in slices 0 and 1. Custom layouts,
emulator IDE headers and partition-only dumps are outside this preview.

Banked treats its own boot slice as local slot 0. CONFIG may label this
IDE0 even when booting another device. Other physical slices are not
automatically assigned. D and E start as empty virtual floppies. For
FAT32 libraries use a separate device. The boot device remains excluded.

On HD1K the reserved tracks cannot hold the full Banked system. Leave
the read-only system file BANKED.SYS in place. Moving, deleting or
repacking it can prevent boot. Back up the entire slice, including
reserved sectors. Individual file copies do not preserve the loader.

Qualification is in emulation. Test on disposable copies before relying
on the result. No physical RC2014 hardware has been tested.
