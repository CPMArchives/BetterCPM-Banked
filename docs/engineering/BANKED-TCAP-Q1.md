# Banked TCAP Q1 — What can a program use today?

26 December 2026 · Engineering audit · Release 1.1 and main df07b9a3

**The four release configurations provide a usable BASIC console. None publishes the paired TCAP 2.0 and MCON 1.0 services to an ordinary COM.** An application can send controls to a known compatible terminal. It cannot ask this release to identify that terminal or guarantee the resulting display. The same code base also contains a working experimental TCAP path. Keep these results separate.

## Release matrix

The cpmsim and Standalone ZIPs matched [the release manifest](../releases/BANKED-1.1.sha256). The factory disk for each cpmsim size and the first Standalone slice with automatic 63K or manual 62K selection were copied before adding a 401-byte guest probe. No release files were edited. The release tag 77b757ac and main df07b9a3 have identical src, profiles and sdk/banked trees. Changes to tools in that interval were studies and decision tooling.

| Guest | COM test | MONITOR | MONITOR ANSI | Function 182 NDR / TCAP / MCON | T2_OPEN |
|---|---|---|---|---|---|
| cpmsim 63 | BIG 64,512 pass | BASIC | rejected | 00 / 01 / 01 | 01 |
| cpmsim 62 | BIG 63,488 pass | BASIC | rejected | 00 / 01 / 01 | 01 |
| RC2014 63 | BIG 64,512 pass | BASIC | rejected | 00 / 01 / 01 | 01 |
| RC2014 62 | MAX62 63,488 pass | BASIC | rejected | 00 / 01 / 01 | 01 |

The probe returned the same ten hex digits, 4100010101, on initial inspection, after the ANSI request and BASIC reselection, and after applications and the maximum COM. IOBYTE 41h has console selector 1 (CRT). NDR 2.0 resolves, establishing a positive control for the lookup mechanism. Status 01 means a lookup miss in [RR_LMISS](../../src/system/rsxresol.mac). The [helper](../../src/utilities/common/tcap2.inc) returns 01 for unavailability. Its first lookup fails, so the probe also queries MCON independently. RSX LIST showed NDR 2.0. No standalone terminal personality carrier was present in the original boot directories.

## End-to-end behavior

| Exercise | Observation across the four guests | What remains open |
|---|---|---|
| BDOS 9, BDOS 2 and BIOS CONOUT | A single packet combines ANSI addressing, rendition and erase with VT52 and ADM-3A addresses. The captured bytes matched exactly on every pass. | Pass-through does not identify or translate a dialect. |
| BDOS 6 input | Injected cursor-up ESC [ A returned as 1B 5B 41. ADMTST also accepted A:[]. | A byte stream is compatible with legacy clients. No shared logical key API demonstrated. |
| ANSITST | Replayed first page over a dirty 80×24 model. Marker at zero-based (5,10), only Reverse highlighted on row 7, Erase KEEP retained, suffix erased and last line cleared. | Limited independent interpretation of recorded bytes. No physical display check. |
| VT52TST and ADMTST | Both emitted their markers and completed. All three test utilities reported parser reset unavailable. VT52 identification and ADM cursor query are omitted by the builder. | No VT52 or ADM terminal rendering certification. |
| HELP MOUNT and PATH | Reached topic selection, quit and displayed the search path. | No active styled HELP session. |
| TED BANKED.TXT | Entered screen mode, changed the first character and discarded it. TYPE confirmed the original title. | Limited editor smoke test. No full redraw or save qualification. |
| Warm returns and limit | Prompts remained usable and maximum-size transients ran. | No active TCAP provider during these size tests. |

The initial automation omitted the carriage return after TED's S command. The corrected run sends S and Return before testing the first edit. The three interactive display utilities require key responses between pages.

## Where the functionality resides

1. **Transport.** The linear cpmsim profile uses simulator console ports. See the [63 KiB adapter](../../profiles/tpa63/linear/src/banked/cpmsim/linear-private.mac). The [HBIOS binding](../../tools/fixtures/hbios103/bind.py) routes to [TX, RX and STATUS](../../src/banked/romwbw/io.mac) through firmware. Port 1 output from the cpmsim ANSI host renderer is platform-specific. Console reception, buffering and delivery belong to character services. A portable key decoder would consume those bytes.
2. **Selection.** [MONITOR](../../src/banked/monitor-cli.mac) uses private function F0h requests 11, 12 and 13. [The switch](../../src/banked/monitor-switch.mac) can only install ANSI in a build containing that image. The BASIC variant denies installation. The [linear builder](../../tools/build_banked_linear.py) shares the [HBIOS build path](../../tools/check_banked_hbios_62k.py), which checks that ANSI is absent. No command can install a missing built-in image by selection alone.
3. **Engineering ANSI integration.** [The module builder](../../tools/build_banked_modules.py) checks a 1,536-byte padded ANSI image, including its 8-byte descriptor. [The prompt](../../src/banked/session.inc) can use private D_TCAP when the ANSI binding matches. That size is neither the full integration cost nor a reservation in the audited release. A private CCP entry is not an application grant.
4. **Clients.** [HELP](../../src/utilities/help/help-view.inc) starts at 80 columns and 22 text rows. With suitable facts it can position a footer and render emphasis. [PATH](../../src/utilities/path.mac) falls back to width 80. [TED](../../src/banked/ted-ansi.inc) has its own cursor, cell, erase and visibility adapter. The [utility builder](../../tools/build_banked_utilities.py) substitutes direct terminal tests. The first two clients can benefit from a working provider without redesigning their UI.
5. **Existing direct contract.** [TCAP 2.0](TCAP-Direct-ABI.md) specifies matching provider indices, eligible routes, an eight-byte facts record and operations 0–7. The client rejects mismatches and rechecks the route on emission. It must rediscover after layout changes. Query returns a pointer, which needs a caller-visible lifetime across bank changes. Initialization and deinitialization reset rendition and parser state. Neither saves a screen.

| Compact source | Rows × columns | Flags | Strong style |
|---|---|---|---|
| [ANSI](../../src/rsx/compact/ansi.mac) | 24 × 80 | 0Fh | reverse |
| [ADM-3A](../../src/rsx/compact/adm3a.mac) | 24 × 80 | 0Fh | reverse |
| [VT52](../../src/rsx/compact/vt52.mac) | 24 × 80 | 07h | plain |

All three describe clear, zero-based absolute position and erase from cursor to end of line. Bit 3 adds strong begin/end. These are fixed logical dimensions. Parsing additional protocol sequences internally does not expose corresponding portable operations. The older RomWBW adapter documented for a 56 KiB layout is separate from Banked 1.1.

## Positive engineering control

Ran [check_banked_services.py](../../tools/check_banked_services.py) on cpmsim. Both 8000h and C000h splits passed normally and with instrumented timer waits. The [fixture](evidence/2.0-bank-services/probe.mac) exercises paired discovery, a caller-visible 24×80 facts record, register preservation on query, refusal of row 24, partial escape reset and raw status routing. Its private registry and gates are test machinery. The two splits are not the 62/63 KiB release profiles. No equivalent positive RomWBW result is claimed.

## Missing capabilities and priorities

| Priority | Gap | Next proof |
|---|---|---|
| First | Portable binding and application discovery | Select a known display explicitly. Query matching ownership and usable facts from an ordinary COM. Make refusal safe on BASIC, redirected and unsupported routes. |
| First | Dispatch and session lifetime | Prove BIOS and BDOS agree, preserve bank and stack, make state independent of the CCP, invalidate stale grants, survive cancellation, warm return, provider change and unload. Keep raw recovery available. |
| First | Platform fit | Measure private code, common data, service storage and application cost. Run the maximum COM with service active and after unload on all four profiles. |
| Next | Configured versus observed geometry, display features and input | Separate personality from renderer. Compare fixed and configurable geometry, wrap and resize handling, cursor visibility, attributes, color, safe spans, key mappings, ambiguous ESC, typeahead and limited terminals. |
| Next | Client consistency and configuration | Establish capability-based fallbacks, CONFIG persistence, SDK examples, HELP, TED and PATH regression tests. No new utility assignment implied. |
| Later | Logical screen and regions | Compare application redraw with MMS-backed cells. Define clipping, ownership, pane scrolling, raw-output invalidation and restoration. The [Model 4 prototype](../../tools/test_screen_region_prototype.py) covers full-width rows only. |
| Later | Cooperative windows | Test overlapping modal layers, cursor and focus restoration, allocation refusal and drop-down menus. Keep virtual consoles and arbitrary suspension separate. |

**Q2 recommendation.** Compare a small client renderer on a configured endpoint with a system-owned paired provider behind a bank-safe interface. The [Banked leaf SDK](../../sdk/banked/README.md) allows one export, no hooks and no calls to BIOS, BDOS or another provider. Two independent leaves would fail the existing same-provider check. A client renderer offers an economical control, but cannot on its own coordinate all legacy output. Establish whether existing private monitor machinery can expose safe service access before proposing a core change. No placement or ABI has been selected.

## Reproduction and limits

From the repository root, set KITS to the directory with published ZIPs and LAB to the directory containing cpmsim, rc2014-usb and RCZ80_std.rom. Use Python 3, z80asm and cpmtools. Each output path must be new. The [driver](../../tools/studies/tcap/audit.py) records console.log and inventory.txt and assembles [the guest probe](../../tools/studies/tcap/probe.mac). Use disposable storage.

```sh
for target in cp rom
do
  for size in 62 63
  do
    python3 -B tools/studies/tcap/audit.py "$KITS" "$LAB" "$target" "$size" "build/q1-$target-$size" || exit 1
  done
done
python3 -B tools/check_banked_services.py --simulator "$LAB/cpmsim"
```

The tested RCZ80_std 3.6.0 firmware was unmodified. Emulator binaries were supplied by the platform lab. The audit excludes physical hardware, separate Combo installations, browser execution, nondefault routes, serial timing stress, exhaustive dialect conformance and visual inspection on real endpoints. The results qualify this baseline only.

| Input | SHA-256 |
|---|---|
| cpmsim | cf9879071f95837cc450dd8f6f46b3be5e784f9ac36ca3ea5afba6b367129f02 |
| rc2014-usb | d6c79396704341e9d9f15f72fdf9f8a686875be10f13ab7069f2ff9d0a7e9629 |
| RCZ80_std.rom | d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb |
| QPROBE.COM | 26a1e093445b7fe5b2571ba304ca8666d09476f9793e3b5b024b3e741dafe202 |
