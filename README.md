# BetterCP/M Banked 1.3

Open files by extension with CONFIG associations and return through three levels of nested shells. Fresh cpmsim R2 installations start in 63K MMS with extended memory and selectable terminals. See the [qualification results](docs/engineering/evidence/2026-12-27-banked-13/README.md).

[Try It Live!](https://cpmarchives.github.io/BetterCPM-Banked/) · [Release guide](docs/releases/BANKED-1.3.md) · [Downloads and checksums](https://github.com/CPMArchives/BetterCPM-Banked/releases/tag/banked-v1.3)

BetterCP/M Banked runs CP/M 2.2 applications on bank-switched Z80 systems.
The 63 KiB profile gives programs **64,512 bytes**. A 62 KiB profile
provides 63,488 bytes. Both support sixteen logical drives, A: through P:,
and 32 user areas per drive.

> [!IMPORTANT]
> **Deliberate departure from CP/M 2.2 in Banked 1.3.**
> After a file is deleted, stock CP/M can recreate a later extent when a
> program retries a random write through a stale file control block.
> BetterCP/M returns `03h` and refuses the repeated extent switch, keeping
> the file deleted. [See the compatibility decision and recovery guidance](docs/user/CPM22-STALE-FCB.md).

## Choose one package

| Package | Use it to | Instructions |
| --- | --- | --- |
| [cpmsim R2](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/banked-v1.3/BetterCPM-Banked-1.3-cpmsim-r2.zip) | Run Banked in Terminal on macOS | [Mac setup](#start-on-macos) |
| [Slices](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/banked-v1.3/BetterCPM-Banked-1.3-Slices.zip) | Add Banked to a standard RomWBW HD1K or HD512 Combo image | [Offline installer and native upgrades](docs/user/INSTALL-SLICES.md) |
| [Standalone](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/banked-v1.3/BetterCPM-Banked-1.3-Standalone.zip) | Boot a dedicated spare device with sixteen HD512 slices | [Whole-device installation](docs/user/INSTALL-ROMWBW.md) |

For developers, download the [SDK](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/banked-v1.3/BetterCPM-Banked-1.3-SDK.zip). Use the [Slices MMS](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/banked-v1.3/BetterCPM-Banked-1.3-Slices-MMS.zip) and [Standalone MMS](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/banked-v1.3/BetterCPM-Banked-1.3-Standalone-MMS.zip) variants only on disposable RomWBW emulator media. Activating MMS destroys MD0 contents.

Verify cpmsim R2 with its [SHA-256 checksum](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/banked-v1.3/BetterCPM-Banked-1.3-cpmsim-r2.zip.sha256). For the original six kits, use [SHA256SUMS](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/banked-v1.3/SHA256SUMS).
The GitHub source archives omit the ready-to-run kits.

Both RomWBW packages require working firmware. Testing used an emulated
RC2014 with RCZ80_std 3.6.0. Physical hardware remains unverified.
**Back up the entire disk before installation.** Use a spare card for
the new image. Flashing replaces the destination layout. Never write
an individual slice as a whole disk.

## Start on macOS

Install Python 3 and Apple Command Line Tools. Extract cpmsim R2 into
Downloads. With the original folder name, paste this into Terminal
from any directory to verify the contents and start Banked.

```sh
(cd "$HOME/Downloads/BetterCPM-Banked-1.3-cpmsim-r2" && shasum -a 256 -c SHA256SUMS && sh Start.command)
```

Press Return to boot. The console starts in BASIC. Run `MONITOR ANSI` and
then `TDEMO` in an 80 × 24 ANSI terminal.

**R2 restores `HELP ASSOC` on all three factory disks.** Older working disks retain their own help library. See [ASSOCIATIONS.md](docs/user/ASSOCIATIONS.md) if the topic is unreadable.

**Profile selection.** On an existing installation the updated launcher keeps ordinary 63K if
`state/63` already exists when it first runs. Choose `sh Start.command mms`,
`sh Start.command 63` or `sh Start.command 62` for one session. Each has
its own disk and images. Use `EXIT` before backing up the whole `state`
folder. Keep earlier kits separate and follow the
[transfer instructions](docs/releases/BANKED-1.3.md#cpmsim-on-macos).

## First checks

Run `VER /V`, `STAT MEM`, `CONFIG /SHOW` and `DIR A:`. Use `BIG` to
test the maximum COM size, except on 62 KiB RomWBW where the command
is `MAX62`. For help run `HELP MOUNT` or `HELP DUP` and press Q to exit.

Always give MOUNT the full filename including .DSK, .IMG or .RAW.
The image geometry must match the configured drive. New images
default to .DSK. On macOS, host images open read-only unless the
launcher grants write access. RomWBW can write directly to images on
FAT12, FAT16 and FAT32. Unmount images before using FAT.COM on that
volume. The [browser session](website/live/README.md) uses temporary
disks and loses changes on reload.

### Variables and aliases in the development build

Use `VAR TAG=` or `ALIAS TEXT=` to delete a name. The older `/D NAME` form
still works. To keep a variable defined with an empty value, use `VAR /E TAG`.
Update scripts that used `VAR TAG=` for this purpose in Banked 1.3.
See `HELP VAR` and `HELP ALIAS` on the rebuilt disks.

### Changing media safely

Close files on every drive using the volume, switch to a different device
and unmount each affected image. For example, from A: use `MOUNT B: /U`
for B:. Check `CONFIG /SHOW` before proceeding. Letters sharing a device
are alternative bindings. Mounting one can make the other inactive.
Use separate devices for images you need at the same time.

Exit cpmsim before changing its backing files externally. On RomWBW,
unmount every image on the host volume before using FAT.COM. Power down
before changing the physical card. Hot swapping is unsupported. Reopen
the image with MOUNT and reopen files from scratch. After a refused
mount, check the active name before writing. The old image can still be
active.

On cpmsim, `MOUNT B: WORK.DSK /RO` forces read-only access. On RomWBW
the FAT provider can refuse a file marked read-only. Keep a protected
original and use a separate working copy.

**If a disk changed unexpectedly, stop writing.** A plausible directory
listing can coexist with stale allocation data. A new file can overwrite
part of an existing one. Preserve a copy of the affected medium before
attempting recovery. Check file contents and allocation ownership on a
copy before resuming work.

## Resident extensions

The Banked service manager runs extensions in a separate bank. The
[SDK counter example](sdk/banked/README.md) exports a service named
`TICK` that a client can call. The current leaf format has no device or
keyboard hooks. The SDK’s original disk setup examples target Banked
1.0. For the 1.1 test procedure see the [acceptance record](docs/engineering/BANKED-1.1-ACCEPTANCE.md).

## Build the RomWBW development version

With Make, Git, Python 3.9+, Udo Munk’s Z80/8080 Macro Assembler 2.1
(`z80asm`) and cpmtools on PATH, run this from the checkout root.

```sh
make romwbw
```

The build works offline without a release kit, ROM file or emulator.
Find the dual-TPA slices and native installers in `build/romwbw/`.
See [RomWBW build and installation](docs/user/INSTALL-SLICES.md) for
the included utilities, disk layouts and upgrade procedure.

## Release and development records

- [Banked 1.1 acceptance results](docs/engineering/BANKED-1.1-ACCEPTANCE.md)
- [Legacy 1.0.3 floppy sets](https://cpmarchives.github.io/BetterCPM-Banked/disk-guide.html)
- [Banked roadmap](docs/engineering/BANKED-1.x-ROADMAP.md)
- [Original 1.0 release](https://github.com/CPMArchives/BetterCPM/releases/tag/banked-v1.0)
- [BetterCP/M Standard](https://github.com/CPMArchives/BetterCPM)

Banked development moved from the original BetterCPM repository's 2.0 branch to this repository's main branch. The inherited history includes shared sources, historical Standard documentation and platform work. Use the Banked release guide for this edition.

See [LICENSE](LICENSE) and [NOTICE](NOTICE) for terms and third-party acknowledgments.

See the [family engineering principle](docs/engineering/FAMILY-ENGINEERING.md) for shared CONFIG behavior and platform limits.
