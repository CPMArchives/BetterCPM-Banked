# Mutable CPX state across command reconstruction

28 December 2026. Feasibility evidence for Standard v1.4.1 (81fcc62d) and Banked 6aebccdb (the same tree as d5dcb13c). These are developer tests with disposable media. They make no change to the 1.3.1 release or the CPX ABI.

## What survives and where

QTEST prints two digits. The first counts calls in the current CPX image. The second counts calls in separate storage. A new first digit of 1 after the transient proves the image was rebuilt. A second digit of 3 proves continuity. Each row below comes from an independent boot.

| Edition and profile | First calls | Maximum COM bytes exercised | Next call | After explicit unload and reload |
|---|---|---:|---|---|
| Standard cpmsim | 11, 22 | 55,808 | 13 | 14 |
| Standard RomWBW HBIOS | 11, 22 | 55,808 | 13 | 14 |
| Banked cpmsim 63K plain | 11, 22 | 64,512 | 13 | 17 |
| Banked cpmsim 63K MMS | 11, 22 | 64,512 | 13 | 17 |
| Banked cpmsim 62K | 11, 22 | 63,488 | 13 | 17 |
| Banked RomWBW 63K plain | 11, 22 | 64,512 | 13 | 17 |
| Banked RomWBW 63K MMS | 11, 22 | 64,512 | 13 | 17 |
| Banked RomWBW 62K | 11, 22 | 63,488 | 13 | 17 |

Standard uses Function 182 inside the CPX to look up STAT and call the checked STATEFUL test RSX. STATTST I initializes it. STATTST C independently checks three mutations, buffer content and pointer relationships. The COM checks its last byte before printing LOADED and warm booting. STAT MEM showed 57,344 bytes initially, 55,808 with STATEFUL and 57,344 after removing it on both systems. The 1,536 bytes are the cost of this particular provider and its supporting allocation. They are not a lower bound for a future implementation. The released cpmsim disk and separately built HBIOS profile resolved the earlier Standard test blockage. Raw unchecked carriers were rejected. A matching checked profile was required.

Banked uses a two-byte test fixture in the three unused bytes after the 219-byte private control component at 4F00h. The experiment uses 4FDBh and 4FDCh on hash-matched images only. These are not public addresses. The 34-byte persistent profile has no unused space. The 512-byte MMS region and the TPA are unchanged. The enabled tests require actual MMS activation. After 13 the next call returned 24, the companion TICK client observed its second increment, duplicate load produced 15, and GET followed by reconstruction produced 16. An explicit unload and reload produced 17. That last result is intentionally a negative control for a fresh instance. The test cells have no owner or removal hook.

A separate direct TICK lookup from the Banked CPX failed to regain a prompt on all six profiles. The transient client had successfully called TICK. In src/banked/console.mac, PRIVATE routes Function 182 to LOCALLOOK, which accepts only S0 and branches to FAIL for another resolved service. Do not assume that a working transient service is callable from a private CPX. The two-byte observation does not qualify an RSX bridge or establish general storage capacity.

## Proposed contract

Offer opt-in storage for declared values with no live addresses. Keep legacy initialization and shutdown. Bind a value to a shell instance, a loaded package instance and a compatible schema. Preserve through ordinary reconstruction, duplicate load and monitor retirement. Clear only after committed removal, incompatible replacement, shell destruction or cold boot. Leave old values intact after failed changes. A service needed during a transient has a different lifetime and may belong in an RSX.

Copying the whole CPX would require preserving executable bytes and repairing runtime pointers as well as loader links. In the earlier Standard mover experiment, an undeclared runtime pointer still referred to 8020h after relocation to 9000h. Reinitializing reset the counter. A ring of values in spare profile bytes is also inadequate. Even one byte per each of four packages exceeds the three-byte gap before identity or lifetime metadata. MMS-only storage would exclude the plain and fallback profiles.

No size, function number, backing store or production layout is selected. Next prove atomic release, compatible and incompatible replacement, failed initialization, nested shell isolation and cleanup under interruption. Neither test fixture implements those policies. No physical machines were tested.

## Reproduction

Use the programs under docs/engineering/evidence/cpx-state-20261228 with Python 3, cpmtools and Udo Munk z80asm. Use absolute paths and leave Python assertions enabled. Each run creates disposable copies. LAB contains Banked-linear/cpmsim, RC2014/rc2014-usb, RC2014/RCZ80_std.rom and RomWBW/romwbw_emu with emu_avw.rom.

For Banked, point MEDIA at the output of tools/build_banked_13.py for the pinned tree. From that checkout set PYTHONPATH to its tools directory. Run events.py once per argument cp, cm, cl, rp, rm and rl. The harness checks the pristine disk digest against 2026-12-28-current-ccp.json before introducing the test CPX. Use only disposable emulated MD0.

For Standard, set PYTHONPATH to Standard v1.4.1 tools. STD_IMAGES is the extracted 1.4.1 cpmsim system images directory. STD_SIM is its qualified cpmsim executable. STD_BUILD is the Standard build directory containing utilities/STATTST.COM from build_stattst.py. Use build_distribution.prepare_profile with cpmsim-fullram and tools/build_romwbw.py --work with a common work root. PROFILES points at its profiles directory. Build STATEFUL.RSX inside each prepared tree using tools/build_stateful_test_rsx.py with BETTERCPM_BUILD_CONTEXT set to that tree's build/profile/context.json. Run both.py flat and both.py rom. Standard uses its native flat memory limits.
