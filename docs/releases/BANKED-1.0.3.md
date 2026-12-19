# BetterCP/M Banked 1.0.3

[Download the complete kit](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/v1.0.3/BetterCPM-Banked-1.0.3.zip) · [Try It Live!](https://cpmarchives.github.io/BetterCPM-Banked/) · [Disk guide](https://cpmarchives.github.io/BetterCPM-Banked/disk-guide.html)

## First boot

The system now boots from physical A into A0 [ROOT]. The 800 KiB default disk includes the operating system, utilities, help, overlays and examples. The browser boots the same disk. Close the browser console to pause it. Resetting or reloading discards browser changes.

On macOS, install Python 3 and Apple Command Line Tools. Extract the entire ZIP to a new writable folder. Use an 80 × 24 terminal. In that folder run

    shasum -a 256 -c SHA256SUMS
    sh Start.command

The launcher builds the supplied cpmsim on first use. Press Return to boot. Try DIR, HELP STAT, STAT MEM /PAUSE or SUBMIT ASK. Space advances a page and Q stops paging. Type H0: to work on an empty disk and ROOT: to return. EXIT halts cpmsim.

## Choose a disk size

Run sh Start.command 160 to try the smallest set. The other selections are 180, 250.25, 320, 360, 720, 800, 1200 and 1440, in KiB. Each selection has independent writable images in its own state folder. The launcher mounts each complete set together. SYSTEM.NDR names the disks and STARTUP.SUB establishes the command path. The smallest set has 21 files and 5 KiB free on A. Leave space for the SUBMIT queue.

Keep older sets separate. Copy individual files across versions. The old shared A/P layout, saved maps, startup scripts and offline disk-management tools are incompatible with these images. Keep the default assignments for access to companion files. To back up a set, exit cpmsim and copy its entire state folder. To reset, rename that folder and relaunch.

## Recovery and scope

Press R at boot for recovery. V verifies the installation, L displays the log and M skips startup. If verification fails, halt and restore a known-good set.

These nine reference geometries use cpmsim BASIC, ABI 2 and the 8000h split with a 62 KiB TPA. Physical floppy controllers and other profiles require separate qualification. The previous release remains available for other profiles. CPX LIST reports the fixed profile. Dynamic CPX loading and RCP.CPX are deferred. RSX LIST shows the NDR 2.0 named-directory service. The six previously documented BIOS compatibility differences remain open.
