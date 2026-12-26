# Q2.1.4 — System monitor versus loadable terminal service

26 December 2026. Isolated installation and dispatch experiment on Banked 4dec2c0a, with Phase F MMS enabled. No changes to the production build. No public ABI proposed.

## What ran

A staged copy adds a tagged experimental branch in the BASIC monitor's otherwise denied install path (private F0h, B=13). Enabling and disabling changes a system-bank flag. The stub remains in place. B loads TERM.RSX through the real BRSX 4 manager. The ordinary Function 182 grant for TPRV reaches both logical operations through a single entry. This is a lower bound for B. It exercises a loadable terminal protocol module without implementing a new two-export manager class. Neither test publishes the production TCAP/MCON pair or takes over arbitrary BIOS output.

Both assemble the same 55-byte body with a private state byte. Query returns 24×80. A deliberately incomplete escape followed by X must return an error. ESC H and a typed home operation must each return the same action. The client renders that action through ordinary BDOS output. The ESC conflict test covers parser recovery only. A 4,096-call loop checks printable R. These are protocol probes, not a general ANSI renderer.

The client is 263 bytes for A and 273 for B, including diagnostics and an unused request block in A. The A switch grows from 71 to 160 bytes in a 204-byte allocation, leaving 44. The difference includes activation, state and code. B leaves the 71-byte switch alone. A 55-byte body exceeds the 52-byte small carrier limit. This test loads the 512-byte wide carrier into its 768-byte service-bank allocation. It does not debit the MMS pool. The preexisting leaf engine occupies 2,044 of 2,048 bytes in the RC builder report. Treat these slot figures separately from the pool, the 512-byte MMS fixed slot and the TPA. The common area was not extended.

The application canary reports two bytes overwritten below SP during the loop. This measures the caller return address only. Banked stacks, firmware and interrupts need independent high-water measurements. No new calls or pushes are in the shared body. Host elapsed times cover the loop and terminal synchronization. Host load and pseudo-terminal batching preclude a speed ranking. In particular A checks the route while B uses a cached ordinary service grant. These paths do different work.

## Reproduce

Use the Phase F kit, assembler, cpmtools and stock RCZ80_std 3.6.0. LAB contains cpmsim, rc2014-usb and RCZ80_std.rom. OUT must be a new scratch location outside the source tree. Run from the repository root with Python assertions enabled. Only use emulated, disposable MD0. The runner initializes and detaches an empty RAM disk before an explicit session claim. Do not point it at persistent media.

```sh
set -e
mkdir "$OUT"
study=tools/studies/tcap214
python3 "$study/stage.py" "$OUT/tree"
python3 -B tools/build_banked_tpa.py "$KIT103" "$OUT/base" --linear --rom "$LAB/RCZ80_std.rom" --mms
python3 -B "$OUT/tree/tools/build_banked_tpa.py" "$KIT103" "$OUT/sys" --linear --rom "$LAB/RCZ80_std.rom" --mms
for case in ac bc ar br
do
  python3 -B "$study/run.py" "$LAB" "$OUT" "$case"
done
```

The first staged packaging attempt omitted documentation. A complete rebuild including the documents produced identical drivea.dsk and Banked-USB.ide. Initial 40-second RC waits expired during startup. The successful campaign allowed 200 seconds. Diagnostics use hexadecimal MMSFREE values. No ROM changes or release media writes were required.

## Observed results

Both cycles in each case passed the same checks. The provider responded before and after BIG verified FD00h and returned through BIOS and BDOS. After removal the probe reported absence. A subsequent BASIC status check succeeded. Each run compared all 512 bytes of the fixed slot with the assembled kernel and padding. Free counts below matched on entry and exit.

| Route | Fixed bytes | Free bytes | BIG passes | 4,096 calls, four wall times in ms |
|---|---:|---:|---:|---|
| A cpmsim | 512 | 122240 | 2 | 258.19, 19.26, 9.06, 11.9 |
| B cpmsim | 512 | 122240 | 2 | 162.38, 14.04, 7.26, 9.18 |
| A RomWBW | 506 | 244992 | 2 | 1952.12, 1992.38, 2012.06, 1951.54 |
| B RomWBW | 506 | 244992 | 2 | 1444.9, 1908.97, 1974.29, 1787.46 |

Use A for the next paired-binding proof. Keep B open for loadable personalities. Current leaves consume a fresh ordinal on every load, so a common service kept installed across personality changes merits comparison. Do not assume that the remaining switch bytes can contain a complete personality. No conclusion on atomic live replacement, failed installation rollback, cold recovery, transparent BIOS interception, active paired-provider TPA, full stack margin or hardware timing follows from these tests.
