# BetterCP/M Banked 1.4.1

Banked 1.4.1 is a corrective release of [Banked 1.4](BANKED-1.4.md). Upgrade from 1.4 using matching system and utility media. Verify the downloaded package against SHA256SUMS and preserve a backup before installing.

## What changed

The memory management system now rejects an allocation request beyond the available allocatable memory cleanly. The existing maximum-size allocation, exhaustion, read/write, deallocation and reuse behavior is preserved. The correction applies to cpmsim and RomWBW MMS implementations. No changes to the discovery interface, storage ownership, hardware requirements, memory layout, CCP or driver activation policy are included.

The underlying core and driver architecture remains Banked 1.4; inherited core banners can still identify that version. The release kit, VER and BANKED.TXT identify the 1.4.1 maintenance release.

## Qualification

[PR #127](https://github.com/CPMArchives/BetterCPM-Banked/pull/127) passed 29/29 developer regression cases and 29/29 independently reproduced cases (6 cpmsim, 23 RomWBW). The assessed correction retains 63K default TPA, 62K fallback, the 512-byte MMS resident ceiling (512 bytes cpmsim, 506 bytes RomWBW), seven cumulative optional RSX admissions and orderly refusal of an eighth. Prior Banked 1.4 driver and operating-system qualifications remain applicable. Physical hardware has not been qualified. See [EDR-1154](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1154).

## Choosing and installing a kit

The six kit types and installation policy are unchanged from [Banked 1.4](BANKED-1.4.md): cpmsim, Slices, Slices-MMS, Standalone, Standalone-MMS and SDK. Preserve backups and use matching media. Do not activate MMS on a device containing live MD0 data. Use disposable emulator media for MMS qualification. See [Slices installation](../user/INSTALL-SLICES.md), [RomWBW installation](../user/INSTALL-ROMWBW.md), and the accompanying DRIVERS.md. The separate opt-in driver images retain the existing 1.4 safety and activation guidance.

Dynamic CCP, CCP relocation, experimental MMS pool sizes and new hardware support are not part of this release.
