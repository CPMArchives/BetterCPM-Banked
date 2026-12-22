# Single 512 MiB filesystems on Banked cpmsim

22 December 2026 · engineering profile · 62 KiB TPA

The optional linear profile uses cpmsim's bank switching and a raw block
service. The existing RomWBW build supplies the Banked BDOS wide record
and directory logic, loader-bank allocation service, device and letter
tables, [runtime DISK.FDB reader](BANKED-RUNTIME-FDB.md), and CONFIG interface.
The cpmsim adapter replaces HBIOS calls and FAT traversal. No guest logic
depends on a collection name, a particular archive letter, or an RCP/M
installation. The assembly binding still uses the shared HBIOS build
templates. This is a separate boot image and emulator profile.

A is the guarded HD512 system disk. B through P can change between
virtual floppy (HOST), hard disk (HOSTHD) and [RAM disk](BANKED-RUNTIME-FDB.md#ram-disk)
(RAM). CONFIG /SAVE persists assignments on the boot disk. Cold boot
starts image devices empty and any configured RAM disk ready for use.

```text
CONFIG /SET H HOSTHD Z80HDB
MOUNT H: TORONTO.DSK /RO
CONFIG /SET E HOSTHD Z80HD
MOUNT E: GAMES.DSK /RO
CONFIG /SHOW
STAT H:
DIR E:
MOUNT H: /U
```

Use uppercase filenames under disks/images. The host checks exact length
and rejects a duplicate open on another unit. Size cannot distinguish
all formats. Choose the matching FDF entry. All mounted files default to
read-only. For disposable work only, CPMSIM_WRITABLE may name one writable
file. An explicit /RO still wins. Keep images private to the emulator.
The controlled-image BDOS omits removable-media checksums. Do not change
files externally while mounted. [DUP](BANKED-RUNTIME-FDB.md#formatting-and-checking-media)
checks mounted media and supports quick and full formatting on writable
images and RAM disks. This profile has no host browser, DUP
image creation, direct directory provider or native RomWBW devices.

## Qualification

Local copies came from the existing RCP/M collection_disk.py snapshot
workflow. The selected cache key appears in the commands below. All four
large images matched their receipt hashes. Five ordinary disks came from
disks/mount. No deployed service or source disk was edited. These results
describe the local snapshots, with no assumption about subsequent live changes.

| Collection | Files | Physical entries | Users | Free KiB |
| --- | ---: | ---: | --- | ---: |
| TORONTO | 685 | 1,045 | 0–10 | 455,712 |
| DOSGG | 571 | 1,133 | 0 | 401,504 |
| OAK | 547 | 1,417 | 0–2 | 368,688 |
| WALNUT | 632 | 4,180 | 0–14 | 25,264 |

Z80HDB uses 536,870,912 bytes, 16 KiB blocks and 8,192 slots.
Z80HD uses 4,177,920 bytes, 2 KiB blocks and 1,024 slots.
GUIDES (5), GAMES (18), INFOCOM (36), BOSKUG (14) and MODERNIF (15)
added 88 files. [Per-volume results](evidence/cpmsim-linear/results.json)
include image digests, users, byte counts and timings for the qualification
sessions. Times include guest scanning and host verification.

* Guest Search First/Next and sequential reads on H matched a separate
  raw-image reader for all 2,523 files. Comparison covered each directory
  entry, user, name, size in 128-byte records and SHA-256 of every file
  including CP/M padding. The probe covers users 0–15 and dense files.
* M through P held the four large volumes while E held GAMES. DIR and
  STAT agreed with independent free counts in both traversal orders.
  Replacing WALNUT with TORONTO on P refreshed allocation state. Missing
  and wrong-size mounts retained the prior media. B, C and I read MMI008,
  HD1K and HD512 samples. A restart restored H's format with empty media.
* PIP rejected writes on all nine archives. Image hashes held. A direct
  port write failed on a synthetic /RO mount even with host write approval.
  The writable test changed only record 4,194,303 in block 32,767 of the file
  in slot 8,191. The entire final 16 KiB block and whole-image digest matched
  predictions. Distinct markers at records 65,535 and 65,536 survived.
* BIG passed with four large mounts and after a write. The original 800 KiB
  distribution booted and listed A on both runtime and linear emulators.
  RomWBW mixed USB and USB regressions passed, including the final block,
  persisted programs, cold boot, file copy and 62 KiB check.

## Caller software

For Z80HDB, BDOS 27 returns HL=0 and DE=free blocks. The 4,096-byte
allocation vector stays banked. Ordinary formats still return a pointer.
DIR uses the extension. The shared engineering STAT now handles that
result and displays free space beyond 65,535 KiB.

On TORONTO user 0, Banked PIP copied 001-004.ZIP to A with [OV] and
DIR showed 412K allocated. The configured SDZ.COM returned no listing.
SD.MAC's FREE20 path dereferences the Function 27 result without checking
HL. That path needs adapting even if startup is fixed. The silent return
alone does not identify its cause. PPIP.COM explicitly aborted for lack
of ZCPR3. Use Banked DIR, STAT and PIP for local storage tests. A future
caller environment must supply compatible tools and enforce caller
permissions separately. This test says nothing about remote access safety.

## Reproduction on the development Mac

Use the existing 1.0.3 kit, z80asm, the pinned z80pack checkout and the
existing snapshot cache. Reserve several GiB for disposable copies.
Each invocation creates a fresh workspace. The final command prints
the caller program hashes and outputs, including known incompatibilities.

```sh
set -e
cd "/Users/nathanael/Documents/ChatGPT/BetterCPM (Banked)/Banked"
L=$(mktemp -d /tmp/banked-linear.XXXXXX)
K=/tmp/b103final/BetterCPM-Banked-1.0.3
R=/Users/nathanael/CPM/RCPM
C="$R/state/directory-collections/20ddaa898001edf4248874c6fb28a57afa4dd268410acf06a31dd3d169a9dd32"
for profile in linear linear-test; do
  python3 -B tools/build_qualified_cpmsim.py --source /Users/nathanael/projects/git/z80pack --profile "$profile" --output "$L/$profile"
done
python3 -B tools/build_banked_linear.py "$K" "$L/demo/disks/drivea.dsk"
python3 -B tools/check_banked_linear.py "$K" "$L/linear-test/z80pack/cpmsim/cpmsim" "$C" "$R/disks/mount" "$L/test"
python3 -B tools/check_banked_linear_callers.py "$K" "$L/linear/z80pack/cpmsim/cpmsim" "$R/source/configured" "$C" "$L/callers"
```

The local Run-Banked-Linear.command uses the separate PlatformLab/Banked-linear
directory beside the repository. To recreate that layout in a fresh folder,
copy the linear cpmsim executable there with demo/disks and put copies of
the nine uppercase archive files under disks/images. The launcher clears
write approval and takes an exclusive session lock. The boot disk remains
writable. See third_party/z80pack/README.md for patch ordering and rollback.
