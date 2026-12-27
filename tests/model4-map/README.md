# Model 4 feasibility checkpoint, 27 December 2026

Banked e18bb1902c243f3b94483d509bf83ce69d16191f. Experimental evidence only. No production files changed. PR #99 remained open at review.

| Machine | Requested TPA | Actual TPA | Fixed MMS trial | Common budget | Margin | Banks / free | A0 and COM | First blocker |
|---|---|---|---|---|---|---|---|---|
| Stock | 63 KiB | unknown | 512 | 768 | unknown | unverified | unrun 504/505 | host abort |
| Stock | 62 KiB | unknown | 512 | 1792 | unknown | unverified | unrun 496/497 | host abort |
| HyperMEM | 63 KiB | unknown | 512 | 768 | unknown | unverified | unrun 504/505 | host abort |
| HyperMEM | 62 KiB | unknown | 512 | 1792 | unknown | unverified | unrun 496/497 | host abort |

One experimental fixed binary serves the four synthetic cases. No complete common image was linked. The numbers in the common column are budgets above FCFFh or F8FFh, not measured footprints. Current 62K fallback normally omits MMS. Neither fallback has qualified this kernel.

## Reproduction

Use Python 3 and Udo Munk z80asm 2.1. Run from the repository root with fresh output directories.

```sh
python3 tools/diagnose_trs80gp_context.py --output study/standard
python3 -B tests/model4-map/run.py study/media-new --emu "$TRS80GP"
python3 -B tests/model4-map/check.py study/media-new
```

Omit --emu for construction alone. Each folder contains the DMK, source, listing and binary. The root contains the kernel and boot listings and results.json. See observations.json for the exact launch arguments and media hashes. The four launches are two memory sizes times two selector controls, independent of TPA. No TPA-specific OS ran. model.log records the independent-of-trs80gp instruction fixture. Assertions must be enabled.

Installed trs80gp 2.5.8 executable SHA-256 8f967e640927af1fb9de3a178bbf0bc4d687124780405885a6daa33a3fee1d9f. Default Model 4 ROM requested, ROM bytes unidentified. Both LaunchServices and WindowServer lookups returned 1100 (BOOTSTRAP_NOT_PRIVILEGED), blocking the Standard smoke test. Each direct launch exited by SIGABRT before any captured text. The manual confirms the two memory switches. The technical reference PDF could not be retrieved. Sources for provisional wiring include the [port table](https://www.trs-80.com/main-internal-ports-and-i-o.htm), [emulator manual](https://48k.ca/trs80gp.html) and [FUZIX selector experiment](https://github.com/EtchedPixels/FUZIX/blob/master/Kernel/platform/platform-trs80/trs80-bank.s). Treat port 90h bits 4–1 and pair order as hypotheses.

## What ran

The Standard f7a1c7f2648b570a0ff653dde1208a4dab0b2b67 stage-zero source matches the local boot.mac blob 4b1dde1b34043961cd1f12652421b0ee95004eb8. Assembled 146 bytes. DMK geometry is 80 cylinders, two sides, ten 512-byte sectors per side. Each image passed structural verification and exact logical readback. ROM would load sector 1 at 4300h. Stage zero selects 82h then 03h, masks interrupts and uses the 0066h NMI handler for sector 3 at 5000h. This replaces Standard stage one with a 278-byte diagnostic.

The fixture starts at 5000h. It executes only the probe instruction subset, assumes the map, and cannot establish real selector semantics. Code relocates to 9000h with SP E000h. Selectors 07h/67h/77h keep the upper half fixed. The guest tags 0000h and 7FFFh in each proposed lower bank and checks 8000h and FFFFh in the upper half. The duplicate control clears the odd half bit. Both positives and both negatives behaved as expected. The probe overwrites low vectors while interrupts are masked. It then uses the original low copy with SP 7000h to enable 8Eh, read F401h, write FFFFh and restore RAM. It tests no actual keyboard event or NMI recovery.

The fixed MMS slot at 5600h–57FFh is system-bank storage, separate from application common space. Current cpmsim and RomWBW kernels assembled at 512 and 506 bytes. The Model 4 experiment first needed 514 bytes with AND 127 for 128 units of 256 bytes per bank. Removing two NOPs restored 512 bytes, SHA-256 8c6db0b5de2878582a543f5fcc501046f288daad91f72754a96ccdb7d25adf88. DISCOVER remains 57D7h and LIMIT 57F0h. Revalidate installer patches and all internal addresses. The 15-byte COPY..CEND fragment from 5630h runs at FF4Fh–FF5Dh. Seven scratch bytes follow through FF64h. The guest tests a 128-byte transfer from bank 3 to FD00h and return to bank 2. No allocator, service tail, RSX or application gateway is installed.

The synthetic caller tests that mover with system stacks 7100h and FF90h, buffers at 0200h, 7FC0h, 8200h and the last legal 128 bytes, comparing all pages after return. The eight one-byte overruns are refused by Python before entry. They provide no evidence about guest rejection. No guest application stack, nested call or interrupt was tested.

## Fit and next experiment

The reference linear 9000h split requires 3 × 36 + 28 = 136 KiB, 8 KiB over stock before a pool. Its private 8000h–8FFFh becomes shared application RAM at an 8000h split. See profiles/tpa63/linear/layout.patch for calls at 8200h, DIRBUF at 8800h and scratch at 8880h. Reclaiming the bootstrap alone does not relocate those live uses. The RomWBW switch assumes independent 16 KiB pages and a system landing page. Neither adapter can be copied unchanged.

The control rebuilds recovered after input delays. All four fresh profiles booted, executed BIG.COM and rejected OVER.COM. See controls.log. The cpmsim 63K reservation is 719 bytes of gateway and data, 32 stack and 17 tail. Both 62K controls use a 32 KiB split and report 1194 + 32 + 43 + 11 + 512 = 1792 bytes, leaving zero slack. A direct extra 22-byte mover and scratch allocation would overflow either cpmsim layout. Reuse or replace adapter space. Do not double-count a relocated mover inside an existing gateway. The 62K control demonstrates a viable size for the underlying bank topology, without the MMS integration or Model 4 drivers. The 63K RomWBW control places 1186 bytes of system gateway in a separate mapping.

A stock trial assigns bank 0 to the application, 1 to fixed upper RAM, 2 to the system including CCP and 3 to services. That leaves zero whole spare banks. Metadata at 1E00h in bank 3 is only a test assumption and needs a coexistence audit. HyperMEM would leave at most 28 additional 32 KiB windows (896 KiB) with those reservations. These are arithmetic bounds. Usable, pinned, managed and free bytes remain unknown. A larger pool cannot change the display aperture at F400h–FFFFh. Neither TPA reduction by 1 KiB nor extra banks alone resolves it.

First obtain a verified Standard boot and native alias results. Then try HyperMEM with one additional private service window and stock with relocated buffers. Share the low console routine if both maps pass. Verify the top-page switch, stack, vectors and all gateway paths before promising either TPA. Complete boot, disk COM limits, BIOS and BDOS file lifecycle, keyboard, scrolling, Ctrl-C, warm recovery, STAT MEM, MMS, RSX and repeated cold starts remain outstanding. No concession recommended on present evidence.
