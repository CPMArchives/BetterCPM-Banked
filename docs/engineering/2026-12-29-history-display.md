# Bank 2 history and display trial

29 December 2026 · BetterCP/M Banked · Experimental continuation of [PR 121](https://github.com/CPMArchives/BetterCPM-Banked/pull/121)

The prototype moves history maintenance, navigation, redraw, cursor placement and line completion into Bank 2. Bank 0 retains the persistent history data, input polling, prompt formatting, counted console output, BDOS calls and the existing command handoff. The dispatcher still uses reconstructed CPXs. This remains a split processor.

## What the change buys

The Bank 0 test allocation grew from 1,384 to **1,967 bytes**. The gain of 583 bytes is distributed across separate regions. The largest single allocation remains **553 bytes**. A new 600-byte component would still need to be split or placed elsewhere.

| Bank 0 inclusive range | Bytes | Former use |
|---|---:|---|
| 218Dh–23A8h | 540 | Editing and history navigation |
| 23ADh–243Eh | 146 | Redraw and cursor control |
| 245Ch–248Ch | 49 | Line completion |
| 2493h–2565h | 211 | History initialization and insertion |
| 2636h–2687h | 82 | Monitor dispatch |
| 288Ah–2AB2h | 553 | Monitor handlers |
| 3990h–3ACFh | 320 | Variable operations |
| 3C3Fh–3C80h | 66 | Retired history fixups |

The ascending test pattern is checked and complemented by B2STAT. The second check expects the complement. All eight deliberately damaged last bytes were detected on separate plain cpmsim boots. Neither the fixed 8,704-byte slot nor the 8,192-byte Bank 2 file shrank. A future consumer must still establish ownership and lifetime. Nothing here reserves extra common memory, a fourth bank or new TPA space. The integration changes only the CCP and its second file. Resident MMS carries forward at 512 bytes on cpmsim and 506 on RomWBW.

## Binding and bank transitions

The existing worker publishes the capacity operand and history address at 38F8h and 38FAh. The shortened list also patches the three remaining editor work references and still ends at MF_DESC. In the first boot trial execution reached 2490h from prompt setup before keyboard input. Reusing that entry produced a halt inside the allocation. A three-byte jump now preserves the entry and invokes initialization on the editor stack. Redraw keeps the entry at 23A9h. Output callbacks save the editor SP separately from the suspended command service.

The live history stays under the Bank 0 directory. A Bank 2 scratch copy at 3B40h is refreshed on demand and committed after changes. Disabled history skips copying. This prototype assumes a valid bound descriptor. An invalid range stops in a diagnostic loop. Recovery, interrupt interleaving, malformed record handling and stack high-water measurements remain open. Keep production unchanged.

## Timing

The [previous observer method](2026-12-29-editor-monitor.md) measures Z80 T-states after Enter through the next poll. Both builds use the append optimization. These are single cpmsim observations.

| Command and profile | PR 121 append | Full copy | Narrow copy |
|---|---:|---:|---:|
| ECHO Z, 63K | 1,485,015 | 1,594,881 | 1,506,561 |
| ECHO Z, 63K MMS | 1,486,573 | 1,596,439 | 1,508,119 |
| ECHO Z, 62K | 1,724,523 | 1,834,389 | 1,746,069 |
| VAR TEST=Works, 63K | 1,730,357 | 1,839,535 | 1,674,799 |
| VAR TEST=Works, 63K MMS | 1,731,915 | 1,841,093 | 1,676,357 |
| VAR TEST=Works, 62K | 1,969,865 | 2,079,043 | 1,914,307 |

The optional narrow path copies six history header bytes during prompt initialization. On the 256-byte variable profile it imports 268 bytes including the directory and exports only the 256 variable bytes. Other capacities use the original 592-byte window. ECHO Z still costs 21,546 extra T-states after Enter. VAR saves 55,558 against PR 121. Recall itself still costs more. The plain 63K Ctrl-K operation before Enter rose from 81,395 to 134,748 T-states. No hardware or RomWBW timing conclusion follows.

## Test scope

Banked supplies 192 history bytes directly in the cold console. Changing the saved BCST record did not select another size. A direct edit to cold code on disposable media triggered recovery. A separate cpmsim test observer varied the initial size and corresponding expected base in memory at the cold composition call site. All nine combinations of 0, 128 and 192 bytes with the three cpmsim profiles passed. The sequence overfills enabled history, checks recent recall or disabled behavior, then verifies variable retention and the complemented allocation. These are instrumented tests. The 384-byte choice would extend below the present session reservation with 128 MCL and 256 variable bytes and was excluded.

The optional narrow build passed the three cpmsim keyboard and timing runs, variable save, clear and reload, alias expansion and the mutable provider exercise. One timed keyboard run stalled during an in-line edit and passed on repeat without a code change. The full-copy build is the cross-platform reference for this study.

The [checked transcripts and timing samples](evidence/history-display.json) cover cpmsim and RomWBW in plain 63K, active MMS 63K and 62K fallback. Each row below used the full-copy build. The CPX provider and seven optional RSXs run on separate boots. Loading the optional provider still takes one of the seven admissions.

| Emulator test | cpmsim | RomWBW |
|---|---:|---:|
| Editor, repeated recall, live input and variable retention | 3/3 | 3/3 |
| Seven mixed RSXs before and after a maximum COM | 3/3 | 3/3 |
| RSX replacement and rollback | 3/3 | 3/3 |
| Return paths and CPX capacity boundary | 3/3 | 3/3 |
| Existing CPX, file and monitor regressions | 3/3 | 3/3 |
| Mutable state, three nested-shell cycles, replacement and provider loss | 3/3 | 3/3 |

The plain 63K and 62K RC2014 mixed tests timed out under concurrent host load on the first attempt. Both completed with longer host waits and identical images. The 127-character limit and refusal of a 128th character were checked on cpmsim only.

## Console exception

On all three RC2014 profiles, the sequence Ctrl-K, Ctrl-K, Ctrl-J executed the older command. The previous PR 121 plain 63K append build produced the same result. A transient [byte probe](../../tools/studies/ccponly/keybyte.py) calls the same BDOS function 6 with E=FFh as the editor. On the plain profiles, sending byte 0Ah returned 0Ah on cpmsim and 0Dh on RC2014. Clearing host INLCR, ICRNL and IGNCR gave the same results. The conversion occurs before the relocated decoder. The exact layer is undetermined. Ctrl-J forward navigation on this console remains unqualified. A separate test checks repeated recall, Ctrl-X discard and live input without using Ctrl-J.

## Reproduction

Use the [split study inputs](2026-12-29-split-ccp.md) for LAB, OLD, PROVIDER and R/profile, and the 1.3.1 cpmsim runtime described in the [editor study](2026-12-29-editor-monitor.md). Use a fresh absolute scratch directory and disposable media. Set PR121 to the append build generated by the [previous linker](https://github.com/CPMArchives/BetterCPM-Banked/tree/a01a48369e8294047b3040e0826edd3a59143cae). Reproduce earlier experiments from their pinned revisions.

```bash
set -eu
p=tools/studies/ccponly
python3 -B "$p/instrument_keys.py" "$RELEASE/runtime" "$R/timed"
python3 -B "$p/instrument_keys.py" "$RELEASE/runtime" "$R/probe" --history
export SIM="$R/timed/cpmsim/timed-ccp" PROBE="$R/probe/cpmsim/timed-ccp"
export R LAB OLD PROVIDER PR121
bash "$p/history_matrix.sh"
```

The driver runs guests sequentially. The original concurrent runs used longer host timeouts under contention. A second build of both sets of media matched byte for byte. The guest sources and production media are unchanged.
