# Banked 1.0.2 RC2 • Standard 1.4.1 command audit

The comparison covers all 48 distinct COM names on the published cpmsim System, Utilities and NOAH disks. Banked has 47 guest counterparts. SYSGEN runs offline to protect the Banked boot store. The offline tests cover exporting, restoring and rejecting a corrupt set. Banked examples, private diagnostics, resident-only commands and third-party applications outside the Standard inventory are outside the comparison.

## Starting point

The packer checks the SHA-256 of the published Standard 1.4.1 distribution and utilities before extracting any payload. [Disk comparison](evidence/banked-1.0.2/binaries.json) reads all 47 guest commands back from every profile. 24 match the original files byte for byte, including FDB and XSUB. 23 differ. The Standard inventory in Utility-inventory.json supplies the reference digests. The only SUBMIT change is the output FCB drive byte from 1 to 2. The Banked CCP consumes B:$$$.SUB. The full ASK example exercises both SUBMIT and XSUB.

[Pristine trials](evidence/banked-1.0.2/stock.json) mount Standard media at H, I and J on disposable BASIC ABI2 8000h disks. Each of 163 probes starts with a fresh boot. A false return flag means no prompt within the observation window, including programs waiting for input. Only the first 600 characters are retained. These are diagnostic observations, not pass counts. The unusual drive placement exposes dependencies on current user, overlay placement and drive limits.

| Changed programs | Reason and retained behavior |
|---|---|
| COPY, DIR, ERA, PIP, REN, TYPE, NOAH | Standard's four-drive bounds reject high drives. Use the same selection routines with the A–P range. Run NOAH in F0 with its overlay. |
| NDR, PATH | Standard expects RSX 1 discovery and its live PATH address. The same commands use Banked named-directory calls and the CCP record bridge. |
| SUBMIT | The boot store occupies physical A. The Banked batch queue lives on B. |
| HELP | Standard cannot find the library from the boot prompt. Search the current area and F0. |
| TED | Standard requires SCRN 1.1. Keep the editor with direct ANSI output. |
| CONFIG, DUP | Standard rejects the private build or requires the four-drive ABI 5 BIOS. Reuse the menu dispatch, prompts and DUP parser. Banked uses logical volumes, bounded transfers and saved selectors. |
| RSX, CPX, VER, MOUNT, STAT, TIME | Standard cannot enumerate RSX 2, manage a fixed CCP, identify Banked, resolve shared image offsets, read the bank map or access the host clock through its old provider. |
| ADMTST, ANSITST, VT52TST | Standard exits at the missing MCON lookup. Retain interactive pages and keyboard input. Use terminal clear sequences and explicitly skip unsupported monitor operations. |

## What changed

| Command | Banked behavior |
|---|---|
| RSX | LIST and /L enumerate providers and report available TPA. LOAD takes a filename, UNLOAD takes a provider ID. Both also accept the .RSX suffix. Legacy package, replacement and /U syntax remain. |
| VER | Plain VER identifies the OS. /V reports CCP, BDOS, BIOS and RSX API and implementation versions from the Banked manifest plus TPA. /BANNER prints the Banked banner. |
| CPX | LIST reports the fixed CCP and available TPA. Standard CPX modules cannot be loaded. |
| MOUNT | Bare MOUNT, /L and /LIST report backing images. A single drive or a bracketed list selects rows. Replacement and eject remain disabled. |
| CONFIG and DUP | Bare commands open the Standard menus. CONFIG C and D inspect the map and media, E opens FDB, F edits the prompt and S saves pending startup settings or a drive map. The Standard physical profile editor, general PDS editor and direct system-track writes are unavailable. |
| ADMTST, ANSITST and VT52TST | Identification and help return without sending test patterns. |
| STAT and TIME | STAT MEM reports the maximum COM size. Quick help covers MEM and LOG and describes the read-only host clock. |

The Banked query handlers use Standard's bounded token matching, with /H and /HELP taking precedence over /VER. RSX and CPX calculate whole KiB from the CALL 5 boundary minus page zero. The normal boot reports 62K. Banked RSX 2 uses service IDs of up to four characters. A drive qualifier on LOAD selects a disk within the current user. For example, the SDK package COUNTER.RSX exports TICK. Use RSX UNLOAD TICK. Do not install Standard RSX 1 packages.

## Evidence

- [Command matrix](evidence/banked-1.0.2/cli.json) compares /HELP, /H, /VER and /VER /HELP /BOGUS on fresh BASIC ABI2 8000h disks, with 18 further command probes per version. Standard uses explicit D: for NOAH, COMPARE and PATCH. All 210 Standard, 206 previous Banked and 206 candidate sessions returned. Replies exclude command echo, prompt, CR and outside whitespace.
- 34 commands match Standard on all four queries. This includes the original LINK and ZSM4 parsers, which do not implement the family switches. R and W select the first query in the mixed example in both editions. Five more commands match the Standard transient help exactly when invoked with a colon prefix on Standard. COPY, DIR, ERA, REN and TYPE expose more options than Standard's default resident commands. Eight commands have intentional Banked differences described above.
- [Guest tests](evidence/banked-1.0.2/utilities.json) exercise 203 exchanges per profile on eight combinations of BASIC/ANSI, ABI 1/2 and 8000h/C000h. Tests include the SDK load/list/unload cycle, malformed requests, 62 KiB COM execution, editing, batch input, file transfers, disk operations and toolchain runs. The script digest identifies the input sequence. Factory manifest digests bind the checks to each disk set.
- [Cold starts](evidence/banked-1.0.2/startup.json) cover cancellation, saving a startup command and NUL route, observing them after restart, restoring the default command and CRT, and booting again on all profiles.
- [Recovery](evidence/banked-1.0.2/recovery.json), [BIOS context guards](evidence/banked-1.0.2/guard.json) and [media replacement and grouped extent checks](evidence/banked-1.0.2/media.json) cover all eight profiles.
- [Independent comparison](evidence/banked-1.0.2/compat.json) rebuilds disposable CCS fixtures for BASIC ABI2 on both splits. Each kit passes the same 239 safe cases per split. The controlled BIOS run with P absent passes 9 of 15 on each. Cases 0433, 0449, 0453, 0454, 0456 and 0458 still fail on both 1.0.1 and 1.0.2. Test 0450 passes when P is absent.

Scope is cpmsim. This is a command and regression qualification, with no claim of exhaustive option permutations, visual terminal certification or complete CP/M compatibility.

## Reproduction

Use the pinned downloads in tools/pack_banked_utilities.py. Extract the Standard cpmsim distribution, blank work disk, Utilities and NOAH as drivea.dsk through drived.dsk in that order. Set old and new to extracted Banked kit folders, std to the Standard disk folder and sim to the patched cpmsim executable. Run from the repository checkout.

    python3 -B tools/pack_banked_utilities.py "$downloads" "$new"
    python3 -B tools/audit_banked_cli.py "$sim" "$std" standard >std.json
    python3 -B tools/audit_banked_cli.py "$sim" "$old/factory/basic/abi2/8000" banked >old.json
    python3 -B tools/audit_banked_cli.py "$sim" "$new/factory/basic/abi2/8000" banked >new.json
    python3 -B tools/audit_banked_cli.py "$sim" "$std" standard ':copy /help' ':dir /help' ':era /help' ':ren /help' ':type /help' >trans.json
    python3 -B tools/check_banked_cli.py std.json old.json new.json trans.json
    python3 -B tools/probe_standard_on_banked.py "$downloads" "$new" "$sim"
    python3 -B tools/check_standard_binaries.py "$new"
    python3 -B tools/check_banked_startup.py "$new" "$sim"
    python3 -B tools/check_banked_utilities.py "$new" "$sim"
    python3 -B tools/check_banked_kit_recovery.py "$new" "$sim"
    python3 -B tools/check_banked_rc2_guard.py --images "$new/factory" --simulator "$sim"
    python3 -B tools/check_banked_rc1.py --images "$new/factory" --simulator "$sim"
    python3 -B tools/compare_banked_kits.py "$old" "$new" "$suite" "$sim"

For changed media use the packer's --stage flag to produce an unqualified test kit before collecting new evidence. The normal build checks the eight manifest digests.
