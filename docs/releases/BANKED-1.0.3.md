# BetterCP/M Banked 1.0.3 RC1

This release targets macOS with the included patched cpmsim. Use fresh disks and an 80 × 24 ANSI terminal. Install Python 3 and the Apple Command Line Tools. Extract the entire kit to a writable directory, open Terminal there and run

    shasum -a 256 -c SHA256SUMS
    sh Start.command

Press Return to boot. The default profile is basic/abi2/8000. For another profile try `sh Start.command ansi/abi2/C000`. Choose basic or ansi, abi1 or abi2, and 8000 or C000. Keep separate working sets. Start one instance at a time. Type EXIT or BYE to halt. Keep factory untouched. Old state directories lack these utilities.

## Changes since 1.0.2

All 47 guest utilities now live in B0. The larger B disk uses MMI008.
Start with the complete new set. Keep old images as backups and transfer
your own files individually. An old B image has different geometry.
The browser and local simulator use different working sets.

Use `STAT MEM /PAUSE` to read the memory map a screen at a time. Press Space
to continue or Q to quit. Without the switch STAT runs continuously.
The default command path is B0. With another path use `B0:HELP STAT`
or type `B0:PATH B0:` to restore the default. See the qualification report
in source/docs/engineering/BANKED-1.0.3-AUDIT.md.

RSX LOAD accepts an optional drive and .RSX suffix in the current user area. RSX UNLOAD takes the provider ID shown by LIST. The SDK example is COUNTER.RSX with provider ID TICK. Existing /L, /U and package replacement syntax still work. Use only Banked packages.

## Using the Standard menus on Banked

Run CONFIG without arguments. A stages a startup command and B selects the list device. S saves pending changes to B31:STARTUP.SUB after confirmation. CONFIG preserves the factory PATH line and declines scripts outside the supported one-record layout. Back up a customized script before editing it. /STARTUP="B0:VER" and /DEFAULT enter the startup editor with a pending command. Press Return, then Ctrl-C to return to the menu and select S. /IOBYTE=65 (CRT), 1 (SER) or 193 (NUL) saves the list route directly. These changes take effect through startup on the next cold boot. Minimal recovery skips startup.

C and D show the current bindings and available formats. E transfers to the Standard FDB workbench. Enter Q and Return to exit to the CCP. The factory catalogue and overlay are in B0 with FDB.COM. The editor cannot install arbitrary geometry in the Banked BIOS. F saves a prompt template. With no pending startup edits, S accepts a drive map such as C=14 O=2. /SHOW keeps the drive listing available to scripts.

DUP opens Standard's format, copy and check menu. Select C followed by H to check the work disk. Use Ctrl-C at the main menu to exit. Treat format and copy as destructive.

## If startup fails

At the initial `R: recovery  Enter: boot` prompt press **R** immediately.
If startup has already hung, stop the simulator and relaunch the same profile.
This menu runs before the command processor. Press one key without Return.

| Key | What happens |
|---|---|
| V | Verify and stay at the menu. A successful check does not run your startup commands. |
| L | Read the startup log. Record the failed step before restarting. |
| S | On ANSI profiles, toggle ANSI off for a plain console. Check the menu says ANSI=off. |
| M | Skip startup and use installed drive defaults. Required checks still apply. |
| B | Retry normal boot with checks. |
| R | Restart initialization. At the initial prompt R enters recovery again. |
| H | Halt the simulator. |

For a garbled display, try **S** then **M** on an ANSI profile. For a broken
startup file, try **M**. At B31 use `B0:CONFIG /SHOW` and `B0:STAT LOG`.
The normal utility search path may be missing. Minimal boot does not repair
the saved configuration. If V reports **Installation failed**, B and M
must refuse to proceed. Halt, preserve the whole working set and restore a
known-good backup for the same profile using the offline instructions below.
If the menu itself never appears, start from a fresh kit in a separate folder.

## First session

At B31 try these commands in order. Use Q to leave a help menu.

    STAT MEM /PAUSE
    STAT LOG
    CONFIG /SHOW
    DIR /WHEREIS B[-]:FDB*.*
    HELP STAT
    D0:
    SUBMIT ASK
    H0:
    PIP NOTES.TXT=C0:DASM.TXT
    NOAH /ADD NOTES.LBR NOTES.TXT
    NOAH /TEST NOTES.LBR

| Factory location | Contents |
|---|---|
| Physical A | Boot image. The guest letter A accesses the upper slice of physical P. |
| B0 | Utilities, Banked system commands, DISK.FDB, FDBVIEW.OVL and NOAH.OVL |
| B31 | STARTUP.SUB, the initial command file |
| C0 | HELP.LBR, BANKED.TXT, DASM documentation and notices |
| D0 | ASK.SUB and ASK.COM, WORK.NDR, supplemental format samples and README.TXT |
| E through P | Empty workspace. H0 is a convenient place for personal files. |

Use `NDR /LOAD D0:WORK.NDR`, then `PATH LAB: DEV: TOOLS:` and `LAB:`.
TOOLS names B0. Try `HELP STAT` at the LAB prompt. HELP looks in the
current area and then C0. Keep the documentation disk at C for that
fallback. FDB loads the default catalogue and viewer from B0. NOAH loads
its overlay from B0. Give your own files explicit names when editing.

For development, assemble with ZSM4 and link with LINK. DLINK requires B0:LINK.COM and a fresh output name. Use DSYM with its LOG. For host transfers R and W use the simulator working directory under state. Only run trusted programs. W can write host files.

## Differences from Standard

The Standard 1.4.1 manuals in Documentation/Standard-1.4.1 are reference material. Use the table above in place of Standard drive assignments. Treat the following Banked instructions as authoritative. The inventory identifies the original Standard inputs. System internals, startup, RSX packages and platform-specific examples differ.

* STAT MEM accounts for three private banks and one shared region. 8000h gives 128 KiB physical RAM and C000h gives 160 KiB. Both have a 62 KiB TPA. STAT LOG displays startup checks. STAT P: DSK: reports filesystem geometry. CONFIG /SHOW includes reserved tracks in image sizes. CONFIG /MEDIA retains format@unit selectors. CONFIG /SAVE validates a complete assignment for cold boot. Back up before editing. B stays on 1. P and A normally share drivep.dsk. Physical drivea.dsk contains the system.
* MOUNT, MOUNT /L and MOUNT /LIST list assignments. Live replacement and eject are disabled to protect the boot image and shared slices. Inspect the catalogue with FDB and leave with Q. Keep active-drive changes in CONFIG. The FDB editor and hardware-specific workflows have not been qualified here.
* DUP /CHECK D: reads a volume. DUP /COPY H: I: replaces the entire matching I volume and reads it back. DUP /FORMAT I: fills all tracks with E5. These include reserved tracks. Check the destination before answering uppercase Y. A failed write can leave partial data. B is protected. Use factory formats only.
* TIME reads the simulator host clock in factory BCD mode. /PROVIDER identifies it. /SET is unavailable. TED uses direct ANSI output. At TED> type S for screen mode. Ctrl-K X saves and exits. Ctrl-K Q quits with a safeguard. Use BASIC with the matching external emulation for ADMTST and VT52TST. Use ANSITST for ANSI. The Standard exercise pages pause for input. ADMTST also asks for A:[] without Return. The RSX 1 parser reset, cursor query and VT52 identification services are unavailable. TED requires an ANSI-capable host even with BASIC. These checks do not certify TCAP or a terminal personality.
* RSX LIST or RSX /L lists Banked providers. Use Banked RSX 2 packages only. XSUB uses Banked batch input. Standard CPX LOAD/UNLOAD, RCP.CPX, BATCHIO.RSX and RSX 1 drivers are incompatible with this fixed CCP profile. CPX LIST reports the fixed profile and TPA. Use the offline procedure below for SYSGEN. No Standard boot tracks or runtime modules should be installed.
* See source/docs/releases/BANKED-1.0-RELEASE-NOTES.md for inherited BIOS hook, disk-table and reset differences. The storage and compatibility qualifications for 1.0 do not constitute a full regression of this build.

## Offline SYSGEN

Stop cpmsim. Save all sixteen disks and the matching map as a single system. Use a new destination for each operation.

    python3 source/tools/banked_sysgen.py export state/basic/abi2/8000/disks MySystem
    python3 source/tools/banked_sysgen.py install MySystem RestoredDisks

The export includes personal files and a checksum manifest. The installer verifies every file. To use a restored set, move the old disks directory to a backup location first, then install into its former path for the same profile. Guest SYSGEN.COM assumes Standard system tracks and is excluded.

## Sources and verification

The modified utility sources accompany this release under source. ZSM4 corresponding source is in source/third_party/zsm4/source.tar.gz. See licenses and the documentation notices. To recreate the release from the project checkout, use tools/pack_banked_utilities.py with a directory containing the four original archives listed in RELEASE.json and a fresh output path. The source tree inside this kit already has the Banked adaptations applied. Run the guest matrix from the checkout with `python3 -B tools/check_banked_utilities.py KIT SIMULATOR`. Tests use disposable copies and require cpmtools.
