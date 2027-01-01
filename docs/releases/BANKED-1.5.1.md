# BetterCP/M Banked 1.5.1

This maintenance correction separates public buffered keyboard input from the
live file-association overlay. In 1.5 an associated interactive application could
overwrite file-handling and return-restoration code, then lose the command prompt
or return with hidden corruption. Persistent disk damage was not established.

Use a complete matching 1.5.1 kit in a fresh location. Verify SHA256SUMS and keep
a backup of existing media. Keep the host, CCP, BIOS, B2HI/B2LO SYS and BAK files,
RCP and driver providers together. Do not copy selected system files into a live
1.5 installation. Use the matching native installer for supported slice upgrades.
The CP/M command-reader file format and both published reader addresses remain
compatible. Command-reader retirement and other 1.6 changes are excluded.

There is no additional bank, TPA reduction, MMS resident expansion, reduction of
the seven optional RSX admissions or firmware change. The line buffer owns 257
private Bank 0 bytes. Reader installation is repacked while retaining its active
and staging records. VER, VER /V and BANKED.TXT identify 1.5.1; independent utility
and core banners may identify earlier versions.

The six kits are cpmsim, Slices, Slices-MMS, Standalone, Standalone-MMS and SDK.
The cpmsim kit retains separate 62K, ordinary 63K and MMS factory disks. The normal
RomWBW kits select ordinary 63K; MMS kits select MMS with TCAP. Their selectors
retain the 62K fallback. Use HD512 or HD1K installers with the matching format;
do not install emulator IDE files as native slices. The SDK is not a boot disk.

Qualification, independent review and the current approval disposition are
recorded in [PR #150](https://github.com/CPMArchives/BetterCPM-Banked/pull/150).
Locally prepared candidates are not publication approval. Hardware qualification
is unchanged. The accepted 1.5 limitations on sustained timer deadlines,
unpaced serial input and unpaced Backspace remain; this correction establishes
no new timing or lossless-stream guarantees. Keep input paced. Do not activate
RomWBW MMS while MD0 holds live data. See the packaged installation, driver,
association, shell and MMS guides.
