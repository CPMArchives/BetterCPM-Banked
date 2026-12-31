# BetterCP/M Banked 1.5

Banked 1.5 delivers the consolidated command-processor programme on the released 1.4.1 baseline. Install a complete matching kit in a fresh location and verify SHA256SUMS. Keep a backup of all existing media; do not mix a 1.4.1 host, CCP, BIOS, B2 segment or provider with 1.5.

## What's new

- Split CCP: command dispatch, editing, history and monitor work use Bank 2 while the shared environment and resident host stay in Bank 0. Gross recovery was 1,967 bytes; 1,770 are assigned to new facilities and 197 remain fragmented (largest gap 82 bytes).
- Dynamic CPX 2.0: RCP.CPX starts with the command environment. CPX LIST, LOAD, UNLOAD and indexed SWAP manage up to four profile entries subject to carrier capacity. Cooperative mutable state is limited to 124 payload bytes per position; use distinct backing files for rollback.
- CCP MINI and CCP DEFAULT select the supported trusted command reader while preserving definitions and working context. This replaces command acquisition, not the complete running CCP.
- EPUSH/EPOP store two environment snapshots; PUSH/POP store eight drive/user pairs. Save definitions before a cold restart when persistence is needed.
- The corrected RomWBW host recipe supports Ctrl-J forward history without changing the stock ROM. Use a matching host that does not translate Ctrl-J to Enter.

See the included CCP.md and CCP-PROGRAMMING.md. Keep the matching B2HI.SYS/B2HI.BAK and B2LO.SYS/B2LO.BAK files with their corresponding host. If neither matching copy is readable, restore from a complete backup rather than mixing system files.

## Qualification and known limitations

The product change is [PR #130](https://github.com/CPMArchives/BetterCPM-Banked/pull/130). Independent Engineering Assurance reproduced 20/20 composed images and eight emulator profiles: cpmsim and RomWBW each at ordinary 63 KiB, 62 KiB fallback, MMS 63 KiB and MMS 63 KiB with TCAP. The 512-byte resident MMS limit (512 cpmsim, 506 RomWBW), seven cumulative optional RSX admissions and existing driver activation policy are preserved. No new memory bank or firmware changes are required. Physical hardware remains outside qualification.

The latency correction improved all 17 measured RomWBW dispatch-overlapping interrupt gaps versus 1.4.1. Command processing still consumes more CPU time. The measurements are not system-wide or worst-case bounds. Bounded CTC service passed independently; sustained timer deadlines were missed by both the 1.4.1 control and 1.5 candidate. Continuous 9,600-baud serial input lost characters on both builds (1.5 improved but was not lossless). Do not rely on lossless unpaced continuous input or sustained deadline guarantees. Unpaced Backspace loss also occurred on the control and candidate. Use paced editing; emulator polling affects the observations and does not establish equivalent hardware behavior. The owner accepted these limitations within the existing driver support scope on 31 December 2026.

The six kits contain matching 1.5 media; driver providers remain opt-in. The release kit, VER and BANKED.TXT identify 1.5; inherited core and independent utility banners may identify earlier versions. The SDK includes the supported new CCP and CPX interfaces. Full CCP replacement, the separate 1.6 architecture study and new hardware qualification are not part of this release.

## Choosing a kit

- cpmsim: separate 62, ordinary 63 and MMS 63 factory disks. New installations default to MMS; the separate provider images allow optional driver activation.
- Slices and Slices-MMS: use the matching HD512 or HD1K installers; the normal high profile is ordinary or MMS with TCAP respectively. Keep the existing 62 KiB selector fallback.
- Standalone and Standalone-MMS: dedicated-device 130 MiB images with the same profile choices.
- SDK: programming documentation and examples, not an installation disk.

Do not activate RomWBW MMS on a device containing live MD0 data. Driver media and console configuration instructions are in DRIVERS.md. Do not install emulator IDE files as native slices. See the existing installation, MMS, association, shell and TCAP guides shipped in the kit.
