# BetterCP/M Banked 1.5.1

Banked 1.5.1 withdraws the live command-reader interface introduced in 1.5. The built-in editor, history, command environment, both stacks and dynamic CPX commands remain available.

## Upgrading from 1.5

- Remove `CCP MINI`, `CCP DEFAULT` and other `CCP name` reader selections from scripts and startup commands. Change MINI's `SHOW` to `ECHO`.
- Review any custom one-record readers. The host no longer loads them. A command named CCP or SHOW can resolve normally if installed separately.
- Verify SHA256SUMS, preserve your previous installation and install a complete matching kit in a new location. The resident host and Bank 2 system and backup files have changed together. Deleting MINI.CCP from a 1.5 disk does not update the host.

This change restores two Bank 0 ranges of 553 and 211 bytes for internal use. The available TPA remains 63 KiB with the 62 KiB fallback. No firmware change or extra bank is needed. The separate offline BCP1 installation tools are unchanged.

## Operating limits

The 1.5 platform and device limitations continue to apply. RomWBW MMS takes ownership of RAM-disk storage. Use disposable media for emulator tests. Continuous 9,600-baud reception and free-running timer deadlines are not guaranteed. Use the matching console build for Ctrl-J history navigation.
