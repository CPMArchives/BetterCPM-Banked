# Optional 63 KiB storage builds

See [Installing the RomWBW preview](../user/INSTALL-ROMWBW.md) for end users.
The standard builders retain their 62 KiB layout. The optional builder
stages the current shared sources in temporary directories and applies
one layout patch per target. Keep these patches synchronized with changes
to the gateway and linker. A failed patch or disagreement in a shared
sector stops the build. Storage code remains in the common source tree.

The linear cpmsim target requires its matching simulator and memory map
(12 private 36 KiB banks and 28 KiB shared). The RomWBW target packs two
layouts in one disk. Automatic selection checks platform, HBIOS revision,
bank layout and boot ROM CRC. The optimized gateway relies on the RC2014
paging hardware and adds overhead to direct BIOS calls including SELDSK.
Use 6 at the selector to force 62 KiB. The selector does not qualify
unrelated hardware or applications using private firmware internals.

## Reproduce in an empty output folder

Use the 1.0.3 build kit with the released 800 KiB drivea.dsk, the
existing Banked build tools, the linear cpmsim binary, the EmulatorKit
source checkout and the stock RCZ80_std 3.6.0 ROM. For the FAT tests
supply SIGMV104.DSK and SIGMV105.DSK under SIGM in the lab folder.
The geometry tests use macOS newfs_msdos and fsck_msdos. They require
a filesystem supporting sparse files for the 34 GiB test.

```sh
python3 -B tools/build_banked_tpa.py "$KIT" "$OUT" --linear --rom "$LAB/RCZ80_std.rom"
cp "$LAB/RCZ80_std.rom" "$LINEAR/cpmsim" "$OUT/"
cp -R "$LAB/SIGM" "$OUT/"
sh tools/rc2014/build-usb.sh "$EMULATORKIT" "$OUT/rc2014-usb"
python3 -B tools/check_banked_large_usb.py "$OUT" --seed "$OUT/Banked-USB.img"
python3 -B tools/check_banked_tpa.py "$OUT"
python3 -B tools/check_banked_boot_media.py "$OUT"
python3 -B tools/check_banked_hosts.py "$OUT" --tpa 63
python3 -B tools/check_banked_geometry.py "$OUT"
python3 -B tools/check_banked_fragments.py "$OUT"
```

The boot package contains only native sectors, instructions and a checksum.
The emulator IDE header stays outside the raw image. The boot test uses
an IDE device with all data sectors zero, then boots independent copies
of the raw disk as CHUSB0 and SD0. It checks the selected unit, executes
BIG and checks the CONFIG save sectors on the boot device.

## Development evidence

Before the geometry change both target disks matched the independent
63 KiB prototypes byte for byte. The linear target executed 64,512 bytes,
rejected another record, copied through RAM256 and enforced a read-only
512 MiB disk. RC2014 ran the 63/62/63 sequence with CONFIG CRC checks,
cold restart and a host comparison of the entire final 16 KiB block.
These checks passed again after widening sector arithmetic. Simultaneous
SD and USB mounts at identical sector numbers passed, including copy,
eject, remount, out-of-bounds partition rejection and filesystem checks.
The sparse USB test formatted an image above 32 GiB and checked both the
affected sectors and an untouched low-address alias. Both TPA layouts
passed the [fragmented image tests](BANKED-HBIOS-62K.md) with 501
clusters on SD and 65,536 clusters on USB. These are emulator results.
No physical CF, SD or USB device was exercised.

Both removable boot tests passed with blank IDE data sectors. SD0 and
CHUSB0 each ran BIG and saved CONFIG on their own native disk. The USB
geometry suite also passed creation, mount, verified copy, mirrored FAT
comparison and fsck at every power of two from 512 through 32,768 bytes
per cluster. The final package was extracted and its SHA-256 verified.

## Standalone slices

The dual build also produces a separate slice package. See
[installing alongside existing systems](../user/INSTALL-SLICES.md).
Reproduce with the same output folder and the upstream RomWBW
Source/Images/diskdefs file. The tests use temporary disk copies.

```sh
python3 -B tools/check_banked_slices.py "$OUT" "$ROMWBW/Source/Images/diskdefs" --slice 6
python3 -B tools/check_banked_slices.py "$OUT" "$ROMWBW/Source/Images/diskdefs" --slice 63
```

The first stage relocates before loading sector 5. The second stage
retains the dual boot selector and uses the base verified by the first
stage. HD512 uses its normal reserved tracks. HD1K keeps the 128 KiB
Banked area in blocks 28 through 59 of BANKED.SYS. Its first four
directory entries are checked at boot. The native sector service excludes
the file's 256 sectors and the 32 reserved sectors from ordinary I/O.
The system reader and CONFIG use the separate raw base. This is a fixed
allocation. Directory sorting, file copying or defragmentation can
invalidate that mapping. The check cannot recover deleted files.

Both standard layouts passed on emulated IDE unit 2 at slices 6 and 63.
Tests used synthetic MBRs and guard data, not complete upstream Combo
installations. Each booted at 63 KiB, copied VER.COM with verification,
saved a RAM drive, then rebooted at 62 KiB and recovered that assignment.
The surrounding bytes hashed identically, and fsck.cpm and cpmcp using
RomWBW diskdefs checked the filesystem and copied data. Installer logic
was checked with simulated file inputs and download capture, including
the upstream HD1K prefix, partial images, occupied slots and overlap.
Physical hardware, writing a card and browser download UI remain untested.

### Official RomWBW 3.6.0 Combo qualification, 23 December 2026

Tested both unmodified six-slice images from the [official package](https://github.com/wwarthen/RomWBW/releases/tag/v3.6.0).
The package SHA-256 matched the published release asset digest
`bdf847d52cf6b4dd522fa81acf32e24c044ecb26f2d9ff8af72def9d6c41ffc2`.
The package's RCZ80_std.rom matched the dual build ROM. The following
checks used the extracted slice preview ZIP and disposable media.

| Layout | Original bytes | With slice 6 | Result |
| --- | ---: | ---: | --- |
| HD1K | 51,380,224 | 59,768,832 | Passed |
| HD512 | 51,118,080 | 59,637,760 | Passed |

Node 24 ran the shipping HTML installer script, substituting the file
picker and download controls. Each output matched the entire original
image followed by the corresponding Banked slice. A second pass over
a copy with blank slice 7 and occupied slice 8 selected 7 and preserved
both neighbours. Chromium could not start in the sandbox. The browser
interface and physical media remain unverified.

All six original systems booted individually from each resulting image.
With one IDE disk, ASSIGN reported A: as the selected slice and I: as
IDE0:6. TYPE I:BANKED.TXT read the expected text in all twelve boots.
Slice 5 (Word Processing) booted ZSDOS and used D:ASSIGN from slice 0.
Banked booted from 2.6 with 63 KiB, copied VER.COM, saved a RAM drive,
then recovered it under the 62 KiB fallback. Both filesystem checks,
extracted copy comparisons and comparisons of every byte outside
slice 6 passed. That first preview exposed only its own slice. The
subsequent native mapping test below covers access in both directions.

Place Binary/hd1k_combo.img, Binary/hd512_combo.img, Binary/RCZ80_std.rom,
Source/Images/diskdefs and the lab rc2014-usb binary in LAB. KIT is
the extracted slice ZIP. Use a fresh output folder for each run.

```sh
node tools/check_banked_combo.mjs "$LAB" "$KIT" "$OUT"
for kind in hd1k hd512; do
  python3 -B tools/check_banked_combo.py "$LAB" "$KIT" "$OUT" banked "$kind"
  python3 -B tools/check_banked_combo.py "$LAB" "$KIT" "$OUT" original "$kind"
done
```

The optional Python action `install` uses Playwright Chromium in place
of the Node harness when browser automation is available.

### Memory budget

Each dual RomWBW build writes `memory-budget.json` beside its images.
Compare component sizes within the same layout between builds. The
62 and 63 sections describe alternative views of RAM. Some components
share addresses at different times. Never add their free counts.
The slices section measures the two independently bounded code regions
in the loader bank. The build warns below 64 bytes and rejects overflow.

The loader service reserves 2000h–7FFFh in the firmware's 8Eh bank.
The two code slots include constants and ROM geometry. The gaps between
them hold disk definitions. The rest includes a 4 KiB allocation vector,
8 KiB of mapping checkpoints, device state, sector buffers and stack.
The first 8 KiB also contain boot and firmware state. No part of this
bank is offered as extended memory. A spare bank requires explicit
firmware and platform approval. Both stock layouts report zero spares.

The workspace map checks fixed buffers against their neighbours using
the assembly listing. A gap is local padding. The stack reservation
does not measure peak stack use.

Run the task-memory model against the dual build.

```sh
python3 -B tools/check_banked_task_memory.py "$OUT/memory-budget.json"
```

With the stock inventory, allocation must fail without changing ownership.
Synthetic extra pages exercise a noncontiguous save and restore, a competing
debugger, exhaustion, stale handles, bounds, zeroing and release. The
model assumes whole pages, packs both consoles with the snapshot and
uses an unbounded host counter. A guest implementation still needs a
handle rollover policy, verified physical transfer routines, stack
measurements and a safe point for switching. The model never changes
a RAM disk or executes a guest task.

### FAT16 and FAT32 on a native boot disk

Use the dual-TPA output directory above and a directory containing
the original six-slice `hd1k_combo.img` and `hd512_combo.img` downloads.
The test uses macOS newfs_msdos and fsck_msdos.

```sh
python3 -B tools/check_banked_boot_fat.py "$OUT" "$COMBO"
python3 -B tools/check_banked_boot_fat.py "$OUT" "$COMBO" --bits 16 --unit 2
python3 -B tools/check_banked_fat16.py "$OUT"
```

The FAT16 run creates a filesystem in the reserved Combo partition on
a disposable image. The fragmentation test uses separate USB and SD
volumes with fixed roots, nested lookup and a cyclic chain. The mixed
test creates a 501-cluster image, checks both FAT16 copies and compares
a file copied from a mounted FAT32 image against the source.

The boot test installs Banked in slice 6 on disposable copies. For FAT32 the HD1K
case retains the FAT16 partition entry and puts FAT32 in the third
entry after that reserved space. The HD512 case uses the second entry
for FAT32 starting at sector 1,064,960. Neither source download contains
a populated FAT16 volume. These fixtures exercise a separate 64 MiB
FAT32 volume. They do not convert existing data.

For each layout, boot the 63 KiB system, discover the host, create an
IBM 3740 image, browse, mount by unit number and copy VER.COM. Reboot
at 62 KiB, mount by name and write a second copy. Check the FAT volume
independently and compare hashes of every byte outside it, including the
native slices, before and after the commands. Take the baseline after
STARTUP.SUB finishes because it writes a temporary submit file to A:.
For rejected layouts compare the entire disk. Invalid cases include a
one-sector intrusion into the native area on each layout, a conflicting
fourth partition and a partition one sector shorter than the BPB requires.

Both TPA layouts passed on emulated IDE0 with HD1K and HD512, SD0
with HD1K, and USB0 with HD512. All four invalid layouts were refused
without changing the disk. The independent FAT checks passed. The
separate-host regression also passed with concurrent SD and USB mounts
and an unpartitioned FAT32 volume. No physical media were tested.

### Native assignments and restart

The loader owns the physical map. Slot 0 follows the boot unit and slice
returned by HBIOS. Native rows store the actual slice in byte 1 and unit in
byte 3. Replay replaces the bootstrap address with the current boot location.
An invalid map falls back to the preceding valid record or defaults. Slots
remain distinct from HBIOS unit numbers. The loader checks capacity, partition
bounds and duplicate unit/slice pairs. HD1K uses a 2048-sector prefix and
16384-sector stride. HD512 uses zero prefix and 16640-sector stride. The
HD1K BANKED.SYS guard applies to the bootstrap slot only.

Private operation 31 returns the cold inventory at 9600h, the boot unit and
slice at 9640h, the native ID at 9642h and the immutable native, RAM and ROM
records at 9700h, 9780h and 9800h. CONFIG and ASSIGN use the same preflight,
reset and commit services. ASSIGN has no resident component.

Run on copies of the official images with the lab and kit above.

```sh
python3 -B tools/check_banked_combo_assign.py "$LAB" "$KIT" hd1k
python3 -B tools/check_banked_combo_assign.py "$LAB" "$KIT" hd512
```

The test boots 2.6, verifies D through I and the real A mapping, edits
a second HBIOS unit in CONFIG, rejects invalid assignments, swaps letters
and transfers a reservation. It saves at 63 KiB and reboots at 62 KiB.
A unique directory entry distinguishes SD0 from IDE0 at the same slice.
Independent host reads compare the copied CP/M records and verify all bytes
outside the Banked slice. Both REBOOT modes must return to the boot prompt.

REBOOT is built twice from src/banked/reboot.mac. The RomWBW build
uses HBIOS reset functions F001h and F002h. On cpmsim the portable build
enters page zero for warm boot or derives the BIOS cold entry from the
WBOOT vector. The portable COM was also exercised on a private BetterCP/M
Standard cpmsim disk. Standard distribution packaging is separate.

## RCZ80_std ROM disk and FAT.COM

Type 4 selects the read-only MD1 device. Probe unit 1 for the RomWBW
memory device, ROM attribute 14h, device number 1, 768 sectors of 512
bytes. ROM384 describes 48 tracks of 64 records, 2 KiB blocks and 256
directory entries. CONFIG compares the FDB row with the immutable
geometry. Neither a saved assignment nor a user-edited FDB may expand
that range. The mapper checks both track and sector. Raw DUP operations
exclude type 4. The disk reader refuses MD1 writes independently of
the hardware mask returned through BDOS function 29. The RAM disk's
directory initialization never runs on MD1.

Both profiles restore JP FFF0h at RST 08h on program entry. The 62 KiB
profile sees the firmware proxy directly. Its fallback sector remapper
now occupies 7AD8h through 7AFBh, followed by the hardware protection
mask and scratch word. Keep the reader below that range. The allocation
and protection helpers starting at 7B20h can use the full 224 bytes.

The 63 KiB gateway publishes the HBIOS signature at the two pointer
locations read by FAT.COM 1.1 (FFFEh) and 1.2 (FFFCh). This is a
signature only. Programs reading other HBIOS data structures directly
need separate tests. During HBIOS disk calls 13h and 14h, the application
page at C000h is temporarily visible at 8000h when the complete DMA
buffer is in C000h..FCFFh. A buffer crossing C000h or extending beyond
FCFFh returns an error. FAT.COM uses a stack buffer in this region.

Run from the repository root. LAB holds the stock 3.6.0 Combo files,
ROM and emulator. KIT holds the dual build, matching emulator, ROM and
the disposable SIGM FAT32 fixture. The small FAT tests use macOS
newfs_msdos. No command formats a user device.

```sh
python3 -B tools/check_banked_combo_assign.py "$LAB" "$KIT" hd1k --fat32 "$KIT/Banked-USB.img"
python3 -B tools/check_banked_combo_assign.py "$LAB" "$KIT" hd512
python3 -B tools/check_banked_rom_fat.py "$KIT"
python3 -B tools/check_banked_tpa.py "$KIT"
```

### Scope of native FAT support

The external utility runs in the TPA and performs its own filesystem
operations through HBIOS. Its FAT support does not extend the private
host probe or image mapper. MOUNT and DUP accept FAT16 and FAT32.
Use FAT.COM for FAT12 file transfers.

| Native operation | Existing code to reuse | Additional work |
| --- | --- | --- |
| List all short names | MOUNT folder scanner and pagination | Relax the DSK filter under a separate option and show attributes. |
| Import a file | Path lookup and FAT chain reader | Stream arbitrary lengths, validate chains and handle the last partial CP/M record. |
| Rename an entry | Short-name validation and directory lookup | Check collisions, attributes, long-name companions and mounted-image ownership. |
| Export a file | DUP allocation, mirrored FAT checks and final directory publication | Handle zero-length files, record padding, replacement policy and failures. |
| Make a folder | DUP allocation and entry publication | Initialize a directory cluster and parent references. |
| Delete files | Chain validation and metadata writes | Protect mounted images and recover partial chain releases safely. |
| Format a host | Firmware sector access | Build partition-aware filesystem geometry and metadata. Keep separate from CP/M image formatting. |

FAT16 uses a fixed root and two-byte links. Only FAT32 updates FSInfo.
FAT12 packs two links into three bytes, sometimes across sectors. For any new
native write operation, check ownership across all drive letters before
changing metadata. The external FAT.COM bypasses those checks.

### Emulator results, 23 December 2026

- FAT16 on IDE0 passed creation, mounting, copying and host checks on
  both Combo layouts in slice 6, using both TPAs. HD1K still selected
  FAT32 when the earlier FAT16 partition was unformatted.
- Fragmented FAT16 SD floppy and USB 512 MiB images passed on both
  layouts, including a cyclic replacement refusal, full floppy format
  and host comparison of the final 16 KiB block. At 63 KiB the mixed
  FAT32 to FAT16 copy matched all 12,288 bytes. Both FAT copies matched
  and fsck_msdos accepted the created volume.
- The FAT16-enabled builds passed ROM FAT.COM transfers on FAT12 and
  FAT16 at both TPA sizes. Native browsing accepted only the FAT16
  fixture of that pair.

- Stock RCZ80_std 3.6.0, HD1K and HD512 Combo, boot 2.6. Both layouts
  passed MD1 listing, duplicate rejection, write rejection, saved mapping
  replay and reboot. The HD512 run selected ROM384 interactively.
- ROM FAT.COM 1.1 copied VER.COM both ways on an 8 MiB FAT12 USB volume
  and a 64 MiB FAT16 SD volume under both TPA layouts. The original FAT32-only
  MOUNT rejected both hosts. On the FAT32 SIGM fixture the HD1K run made a directory,
  exported and renamed VER.COM at 63 KiB, imported it at 62 KiB and
  deleted the FAT file. The returned CP/M records matched byte for byte.
  Separate FAT.COM 1.2 directory probes passed at both TPA sizes.
- The TPA suite passed the cpmsim regression, final 512 MiB image block,
  RAM disk, 63/62/63 switching, size limits and saved CONFIG tests.
- No physical hardware, host formatting or simultaneous changes to
  mounted images were tested.
