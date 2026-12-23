# BetterCP/M Banked

[Project website](https://cpmarchives.github.io/BetterCPM-Banked/) · [Download the complete 1.0.3 kit](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/v1.0.3/BetterCPM-Banked-1.0.3.zip) · [Release guide](docs/releases/BANKED-1.0.3.md)

BetterCP/M Banked runs CP/M 2.2 applications on bank-switched Z80 systems. The cpmsim reference system provides a **62 KiB transient program area** with three private banks and shared memory.

## Banked 1.1 candidate

See the [candidate guide](docs/releases/BANKED-1.1.md) for cpmsim,
RomWBW Combo and standalone disk choices. See the
[qualification notes](docs/engineering/BANKED-1.1-RC1.md) for the
combined package build and regression commands.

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

## Run 1.0.3 on macOS

Download the release kit above. GitHub's automatic source archives omit the ready-to-boot disks. Install Python 3 and Apple Command Line Tools. Extract the kit to a fresh writable folder and run these commands in that folder.

```sh
shasum -a 256 -c SHA256SUMS
sh Start.command
```

Press Return to boot at A0 [ROOT] or R for recovery. Try DIR, HELP STAT, STAT MEM /PAUSE and SUBMIT ASK on the default 800 KiB disk. Use H0: for work, ROOT: to return and EXIT to halt.

## What ships

Nine disk sets from 160 to 1,440 KiB share the cpmsim BASIC profile with ABI 2 and an 8000h split. Run sh Start.command 160 for the smallest set. Keep working disks from previous versions separate. The [disk guide](https://cpmarchives.github.io/BetterCPM-Banked/disk-guide.html) lists every file. [Try It Live!](https://cpmarchives.github.io/BetterCPM-Banked/) boots the same 800 KiB image in your browser.

- [Distribution and recovery tests](docs/engineering/BANKED-1.0.3-AUDIT.md)
- [Banked roadmap](docs/engineering/BANKED-1.x-ROADMAP.md)
- [Original 1.0 release](https://github.com/CPMArchives/BetterCPM/releases/tag/banked-v1.0)
- [BetterCP/M Standard](https://github.com/CPMArchives/BetterCPM)

Banked development moved from the original BetterCPM repository's 2.0 branch to this repository's main branch. The inherited history includes shared sources, historical Standard documentation and platform work. Use the Banked release guide for this edition.

See [LICENSE](LICENSE) and [NOTICE](NOTICE) for terms and third-party acknowledgments.

See the [family engineering principle](docs/engineering/FAMILY-ENGINEERING.md) for shared CONFIG behavior and platform limits.
