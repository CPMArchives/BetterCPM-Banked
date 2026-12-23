# BetterCP/M Banked for RomWBW — version 1.1

Use a dedicated spare USB stick, SD card or CompactFlash card. The target
computer must already run RomWBW with a working driver for that device
and 512-byte sector access. This image does not install firmware.
The test system is an emulated RC2014 running RCZ80_std 3.6.0.

## Prepare the boot device

1. Back up the entire target. Writing this image destroys the existing disk
   layout. Disconnect other removable drives to avoid selecting one by mistake.
2. Extract the package. Check Banked-Boot.img against SHA256SUMS.
   On macOS run `shasum -a 256 -c SHA256SUMS` in the extracted folder.
   On Linux use `sha256sum -c SHA256SUMS`. On Windows use
   `Get-FileHash .\Banked-Boot.img -Algorithm SHA256` and compare the hash.
3. In a raw disk image writer such as balenaEtcher, select Banked-Boot.img
   as the source. Select the whole spare device by model and capacity.
   Check the destination again, flash and let verification finish.
   The image contains 136,314,880 bytes (130 MiB). A larger device is fine.
   No partitioning or formatting is required. Copying the file into a
   FAT directory will not boot the system.
4. Decline any offer to initialize or format the written device. Eject it
   safely and attach it to the powered-off target.

## Boot and check

1. Start the machine and find the device in the RomWBW disk list.
   At the Boot prompt enter its unit number and press Return for slice 0.
   Our emulator uses 2 for IDE0, 4 for SD0 and 5 for CHUSB0. Use the
   numbers shown by your own firmware. A missing device needs attention
   at the firmware or hardware level before Banked can load.
2. At the Banked selector press Return for automatic selection. On the
   qualified RC2014 profile, 6 requests the 62 KiB fallback. Other
   firmware may default directly to the portable build.
3. At the CP/M prompt run DIR A: and STAT MEM. With 63 KiB run BIG.
   With 62 KiB run MAX62 instead. Use CONFIG /SHOW to inspect drives.
   Use ASSIGN /L to list native units and ASSIGN to see the active map.
   REBOOT /C returns to the RomWBW boot prompt.
4. Keep the boot device connected. This 16-slice raw image has no
   FAT partition. Use MOUNT /HOSTS to find a separate FAT device
   and MOUNT /DIR SD0:/SIGM/ if that directory exists on a second card.
   Standard 64-slice RomWBW installations can also use a separate
   FAT12, FAT16 or FAT32 partition on the boot disk.

MOUNT requires an explicit .DSK, .IMG or .RAW extension. MOUNT /DIR
lists all three. DUP /CREATE adds .DSK when the extension is omitted.
Use raw sector images matching the configured drive geometry.

The image contains sixteen native HD512 slices, each with 8 MiB of data
and 128 KiB reserved. Any extra capacity is outside this layout.
Banked-USB.ide includes an emulator header. Banked-USB.img is a FAT32
test library. Neither is the raw boot image. Physical hardware remains
unverified. Use disposable media only.
