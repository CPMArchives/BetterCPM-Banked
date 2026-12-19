# BetterCP/M Banked

[Project website](https://cpmarchives.github.io/BetterCPM-Banked/) · [Download the complete 1.0.2 kit](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/v1.0.2/BetterCPM-Banked-1.0.2.zip) · [Release guide](docs/releases/BANKED-1.0.2.md)

BetterCP/M Banked runs CP/M 2.2 applications on bank-switched Z80 systems. The cpmsim reference system provides a **62 KiB transient program area** with three private banks and shared memory.

## Run 1.0.2 on macOS

Download the release kit above. GitHub's automatic source archives omit the ready-to-boot disks. Install Python 3 and Apple Command Line Tools. Extract the kit to a fresh writable folder and run these commands in that folder.

```sh
shasum -a 256 -c SHA256SUMS
sh Start.command
```

Press Return to boot or R for recovery. Try `B1:WHO`, `STAT MEM`, `BIG` and `SUBMIT ASK` at B31. Use H0 for work and EXIT to halt. Keep 1.0 working sets separate.

## What ships

The release includes eight profiles, bootable disks, 47 guest utilities, an offline SYSGEN tool, HELP, manuals and corresponding source. CPX reports the fixed profile and MOUNT lists mappings. Read the [compatibility notes](docs/releases/BANKED-1.0-RELEASE-NOTES.md) before relying on public BIOS hooks or disk table edits.

- [Utility audit, recovery tests and independent comparison](docs/engineering/BANKED-1.0.2-AUDIT.md)
- [Banked roadmap](docs/engineering/BANKED-1.x-ROADMAP.md)
- [Original 1.0 release](https://github.com/CPMArchives/BetterCPM/releases/tag/banked-v1.0)
- [BetterCP/M Standard](https://github.com/CPMArchives/BetterCPM)

Banked development moved from the original BetterCPM repository's 2.0 branch to this repository's main branch. The inherited history includes shared sources, historical Standard documentation and platform work. Use the Banked release guide for this edition.

See [LICENSE](LICENSE) and [NOTICE](NOTICE) for terms and third-party acknowledgments.
