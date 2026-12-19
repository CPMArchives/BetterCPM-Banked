# Banked 1.0.2 candidate • Standard 1.4.1 command audit

The comparison covers all 48 distinct COM names on the published cpmsim System, Utilities and NOAH disks. Banked has 47 guest counterparts. SYSGEN runs offline to protect the Banked boot store. The offline tests cover exporting, restoring and rejecting a corrupt set. Banked examples, private diagnostics, resident-only commands and third-party applications outside the Standard inventory are outside the comparison.

## What changed

| Command | Banked behavior |
|---|---|
| RSX | LIST and /L enumerate providers and report available TPA. LOAD takes a filename, UNLOAD takes a provider ID. Both also accept the .RSX suffix. Legacy package, replacement and /U syntax remain. |
| VER | Plain VER identifies the OS. /V reports CCP, BDOS, BIOS and RSX API and implementation versions from the Banked manifest plus TPA. /BANNER prints the Banked banner. |
| CPX | LIST reports the fixed CCP and available TPA. Standard CPX modules cannot be loaded. |
| MOUNT | Bare MOUNT, /L and /LIST report backing images. A single drive or a bracketed list selects rows. Replacement and eject remain disabled. |
| CONFIG and DUP | Help describes the installed drive map and logical volumes. Standard hardware configuration and physical disk menus do not apply. |
| ADMTST, ANSITST and VT52TST | Identification and help return without sending test patterns. |
| STAT and TIME | STAT MEM reports the maximum COM size. Quick help covers MEM and LOG and describes the read-only host clock. |

The eight new query handlers use Standard's bounded token matching, with /H and /HELP taking precedence over /VER. RSX and CPX calculate whole KiB from the CALL 5 boundary minus page zero. The normal boot reports 62K. Banked RSX 2 uses service IDs of up to four characters. A drive qualifier on LOAD selects a disk within the current user. For example, the SDK package COUNTER.RSX exports TICK. Use RSX UNLOAD TICK. Do not install Standard RSX 1 packages.

## Evidence

- [Command matrix](evidence/banked-1.0.2/cli.json) compares /HELP, /H, /VER and /VER /HELP /BOGUS on fresh BASIC ABI2 8000h disks, with 18 further command probes per version. Standard uses explicit D: for NOAH, COMPARE and PATCH. All 210 Standard, 206 previous Banked and 206 candidate sessions returned. Replies exclude command echo, prompt, CR and outside whitespace.
- 31 commands match Standard on all four queries. This includes the original LINK and ZSM4 parsers, which do not implement the family switches. R and W select the first query in the mixed example in both editions. Five more commands match the Standard transient help exactly when invoked with a colon prefix on Standard. COPY, DIR, ERA, REN and TYPE expose more options than Standard's default resident commands. Eleven commands have intentional Banked differences described above.
- [Guest tests](evidence/banked-1.0.2/utilities.json) exercise 169 exchanges per profile on eight combinations of BASIC/ANSI, ABI 1/2 and 8000h/C000h. Tests include the SDK load/list/unload cycle, malformed requests, 62 KiB COM execution, editing, batch input, file transfers, disk operations and toolchain runs. The script digest identifies the input sequence. Factory manifest digests bind the checks to each disk set.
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
    python3 -B tools/check_banked_utilities.py "$new" "$sim"
    python3 -B tools/check_banked_kit_recovery.py "$new" "$sim"
    python3 -B tools/check_banked_rc2_guard.py --images "$new/factory" --simulator "$sim"
    python3 -B tools/check_banked_rc1.py --images "$new/factory" --simulator "$sim"
    python3 -B tools/compare_banked_kits.py "$old" "$new" "$suite" "$sim"

For changed media use the packer's --stage flag to produce an unqualified test kit before collecting new evidence. The normal build checks the eight manifest digests.
