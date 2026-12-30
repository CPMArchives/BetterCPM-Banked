# BetterCP/M Banked 1.4

Use the matching 1.4 system and provider media. Verify each extracted kit against SHA256SUMS before first use.

## What's new

Banked 1.4 introduces loadable RSX 2.0 character drivers on cpmsim and RomWBW. Applications can use the existing CP/M character-device interfaces while device-specific services are supplied by loadable providers. The qualified architecture includes driver installation, selection, routing and removal, and supports the tested real-time clock (RTC), serial I/O (SIO), counter/timer (CTC) and printer providers. Provider availability depends on the machine. The existing activation policy remains unchanged: drivers are opt-in.

Printer recovery can request operator intervention when output stalls and preserve ordinary keyboard input for the application. During a raw terminal LIST question, use Ctrl-] followed by R to Retry or S to Skip; bare R and S remain application input. Double Ctrl-] to enter one literal prefix. Automatic Skip at eight queued keys remains the approved policy; skipped printer output can be lost.

The driver system coexists with nested shells, the extended command processor, user-defined file associations, CPX and 63K TCAP in the tested configurations. It requires no additional memory bank or reduction of the existing TPA.

## Using the loadable drivers

Use only the provider media that matches the driver-aware system image and platform. The original boot defaults and activation policy are retained; no driver is automatically selected merely because its package is present.

On cpmsim the PORT provider supplies the file-backed printer or auxiliary route. On the qualified alternate RomWBW SIO emulator, use SIOB only with firmware that has configured both SIO channels and selected channel A for the console. Never use SIOB on an ACIA-console machine: its ports overlap the console. DVR A selects printer output, DVR B selects auxiliary output and DVR X selects the screen; a bound driver must be unbound before unloading. TIME and CTCH services are platform-specific. Consult [the driver notes](../../study/device-io/README.md) for the matching media, command examples, service limitations and recovery guidance.

## Memory and platforms

| Configuration | TPA | Resident MMS | Integrated result |
| --- | ---: | ---: | --- |
| cpmsim 63K BASIC and TCAP | 64,512 bytes | 512 bytes | PASS |
| cpmsim 62K BASIC fallback | 63,488 bytes | No fixed MMS module | PASS |
| RomWBW 63K BASIC and TCAP | 64,512 bytes | 506 bytes | PASS |
| RomWBW 62K BASIC fallback | 63,488 bytes | No fixed MMS module | PASS |

Seven cumulative RSX admissions succeeded with the eighth refused and service continuing. This is not a promise of seven simultaneous drivers. Legacy application compatibility and the integrated keyboard, printer, storage and shell paths passed within the qualified scope.

## Upgrading

Keep an intact backup of the previous installation. Use matching system media and utilities together. Do not copy isolated system files from the new installation over an older boot image. For cpmsim keep the previous state directories and extract the new kit separately. For RomWBW back up the whole medium; use a spare device for the standalone image and select the correct HD1K or HD512 layout for a slice installation. Preserve the existing MMS activation and MD0 cautions. See [the 1.3 installation and migration guidance](BANKED-1.3.md), [Slices installation](../user/INSTALL-SLICES.md), [RomWBW installation](../user/INSTALL-ROMWBW.md) and [driver preparation and recovery notes](../../study/device-io/README.md).

## Qualification and limits

The agreed release scope is [EDR-1151](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1151). The family [release check #115](https://github.com/CPMArchives/BetterCPM/actions/runs/52682830586) passed on 30 December 2026 after central consolidation. The release's engineering baseline is [the PR #98 merge](https://github.com/CPMArchives/BetterCPM-Banked/commit/664459e593f14627289781a8c3b41a135e3079f3). The developer campaign passed 127/127 scenarios; independent Engineering Assurance passed 135/135. The four EA-98 findings are closed in the qualified scope and post-merge verification passed. See [integrated remediation evidence](../../study/device-io/combined/HANDOFF.md) and [PR #98](https://github.com/CPMArchives/BetterCPM-Banked/pull/98). These results cover the engineering baseline. Release identifiers and packaging were checked separately.

Physical hardware has not been qualified. The shared buffer is supported for synchronous single-caller 512-byte physical-sector operation; larger sectors, asynchronous and reentrant storage are outside this qualification. TCAP qualification is 63K only. Future MMS minimum-memory work, dynamic CCP and CCP relocation are separate programmes; they are not included in or prerequisites for this release.

## Choosing a kit

- **cpmsim** includes the 62K, ordinary 63K and 63K MMS factory disks. New installations default to 63K MMS. Existing working disks keep their settings.
- **Slices** and **Slices-MMS** contain HD512 and HD1K slice installers. Use the layout that matches your existing RomWBW installation.
- **Standalone** and **Standalone-MMS** contain a 130 MiB dedicated-device image. Both editions retain the 62K fallback.
- **SDK** contains examples and sources for MMS, shells, terminal support and drivers.

The platform kits also contain separate driver-aware HD512 emulator images. See DRIVERS.md for the profiles and safe device selection. The ordinary factory images retain their previous activation policy. The SDK contains source examples instead of boot disks. SOURCE.txt records the release source revision.
