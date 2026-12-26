# Selecting a terminal on Banked 63K

Use the MONITOR.COM supplied on a matching TCAP profile disk. Boot starts in BASIC. At the CCP prompt, run one of these commands.

| Command | Effect |
| --- | --- |
| MONITOR | Show the selected console and availability of TCAP |
| MONITOR ANSI | Interpret ANSI sequences and provide TCAP 2.0 with reverse video |
| MONITOR DEC | Use the ANSI personality with DEC Special Graphics for window borders |
| MONITOR VT52 | Interpret VT52 sequences and provide TCAP 2.0 without reverse video |
| MONITOR BASIC | Return to basic console output and withdraw terminal services |

The personality describes what the **application sends**. All three profiles render an 80-column, 24-row screen on an ANSI-capable host terminal. Select CRT routing before changing the console. Use BASIC for plain output. Selection lasts across ordinary program returns. A cold restart restores BASIC.

Use `MONITOR DEC` only on hosts supporting DEC Special Graphics in G0 with ASCII restored by ESC ( B. This is an explicit selection. The system does not probe the host. If borders appear as letters, use `MONITOR ANSI`. Both ANSI and VT52 use ASCII borders.

Run `TDEMO`, press **T**, then **Enter**. Use **D** for details, **Esc** to uncover each layer and **Q** to exit. The [client example](../../sdk/banked/tcap/README.md) includes a [captured preview](../engineering/evidence/2026-12-26-tcap-regions/help.svg).

The 62K fallback retains BASIC. On the dual RomWBW disk, requesting a managed personality there reports that the matching 63K profile is required. The original 62K cpmsim disk has its own monitor utility.

## If selection fails

A rejected change can indicate a console route other than CRT, a mismatched image, or page-zero data owned by another extension. Leave that data alone. Check the active route and use MONITOR to inspect the console. If the previous display is still active but discovery fails, MONITOR reports TCAP unavailable. Return to BASIC and resolve the conflict before reinstalling. Do not copy the command between systems.

## Application interface

Use the existing [TCAP 2.0 helper](../../src/utilities/common/tcap2.inc). T2_OPEN resolves both TCAP 2.0 and MCON 1.0 through Function 182, checks their common owner and verifies the route and facts. Use T2_EMIT after successful discovery. Reopen after changes to the console or registry. The two services belong to one provider and leave all seven ordinary RSX positions available. RSX LOAD cannot replace either name.

For this profile, reserve 0040h through 0057h in the transient view of page zero. Cold startup clears those bytes. A successful installation publishes two eight-byte call entries and eight bytes of facts. A later installation accepts an all-zero span or an exact known template. Ordinary program launch does not rewrite this span. BASIC leaves the bytes in place with inactive dispatch. A program that changes this area must not call cached pointers. Zero-filled reservations cannot be detected. Functions F7h and F8h are internal adapter calls. Use the helper instead of depending on these addresses or functions.

## Building

From the repository root with the Banked build prerequisites and the verified 1.0.3 input kit, select a new output directory.

```sh
python3 -B tools/build_banked_tcap.py "$KIT" "$OUT" --rom "$LAB/RCZ80_std.rom"
```

Omit the ROM argument for cpmsim alone. Add `--shells` only in a checkout with the optional Banked shell builder. The standalone profile does not require the shell branch. The unchanged default build does not include this extension. See the [qualification notes](../engineering/evidence/2026-12-26-tcap-monitor/README.md) for emulator tests.
