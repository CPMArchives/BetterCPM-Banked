# BetterCP/M Banked 1.4

Release-preparation draft, 30 December 2026. Publication is not authorized. The package names, media checksums and installed version identifiers will be finalized from the actual 1.4 build, not from the earlier 1.3 or 1.3.1 kits.

## What's new

Banked 1.4 introduces loadable RSX 2.0 character drivers on cpmsim and RomWBW. Applications can use the existing CP/M character-device interfaces while device-specific services are supplied by loadable providers. The qualified architecture includes driver installation, selection, routing and removal, and supports the tested real-time clock (RTC), serial I/O (SIO), counter/timer (CTC) and printer providers. Provider availability depends on the machine. The existing activation policy remains unchanged: drivers are opt-in.

Printer recovery can request operator intervention when output stalls and preserve ordinary keyboard input for the application. Automatic Skip at eight queued keys remains the approved policy; skipped printer output can be lost.

The driver system coexists with nested shells, the extended command processor, user-defined file associations, CPX and 63K TCAP in the tested configurations. It requires no additional memory bank or reduction of the existing TPA.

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

The release's engineering baseline is [the PR #98 merge](https://github.com/CPMArchives/BetterCPM-Banked/commit/664459e593f14627289781a8c3b41a135e3079f3). The developer campaign passed 127/127 scenarios; independent Engineering Assurance passed 135/135. The four EA-98 findings are closed in the qualified scope and post-merge verification passed. See [integrated remediation evidence](../../study/device-io/combined/HANDOFF.md) and [PR #98](https://github.com/CPMArchives/BetterCPM-Banked/pull/98). These are engineering qualification results, not a completed 1.4 package build or an independent assessment of later release metadata.

Physical hardware has not been qualified. The shared buffer is supported for synchronous single-caller 512-byte physical-sector operation; larger sectors, asynchronous and reentrant storage are outside this qualification. TCAP qualification is 63K only. Future MMS minimum-memory work, dynamic CCP and CCP relocation are separate programmes; they are not included in or prerequisites for this release.

## Package status

Release media, version identifiers, package checksums and final download references remain pending production. Retain the existing cpmsim, RomWBW slice and standalone, and SDK packaging approach, including applicable profile variants and existing device activation policy. No published release or tag is created by this draft.
