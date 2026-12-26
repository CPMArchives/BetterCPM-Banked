# Production interrupt entry and the MMS stack allowance

26 December 2026. BetterCP/M Banked 1.1 63 KiB profiles, expanded cpmsim and RC2014 emulators. [Results, image hashes and trace excerpts](results.txt) · [adverse timing baseline](../mmsirqstack/README.md).

## What was measured

The 16 bytes apply to the interrupted stack, including the hardware PC push. There are two separate questions. How much of that stack does the platform consume, and is its interrupt path usable while MMS has other banks selected?

* **cpmsim** uses [console input and status ports 1 and 0](../../../profiles/tpa63/linear/src/banked/cpmsim/linear-private.mac). All three boots exercised both ports. No timer-port writes, active timer samples or accepted maskable interrupts were observed. There is no production console ISR to qualify in this path. The emulator's optional timer, application handlers and the previous private IM 2 guest are different cases.
* **RCZ80_std** uses the [FW wrapper](../../../src/banked/romwbw/io.mac) around HBIOS calls. The CPU pushes PC (2 bytes). The CALL at 0038h pushes another word. FF60h exchanges HL with that word and saves SP. FF65h loads SP with FF00h. The deepest observed firmware SP was FEF2h. The handler therefore used four bytes on the interrupted stack and 14 on the HBIOS stack. FF83h restores SP, followed by POP HL, EI and RETI. This matches RomWBW v3.6.0 Source/HBIOS/hbios.asm HBX_INT, non-Z280 branch, and the ACIA receive path in Source/HBIOS/acia.asm. The RCZ80_std.rom in the supplied release archive and the test ROM have identical SHA256 d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb.
* Across the three RC boots 11 + 164 + 165 ACIA entries returned to their recorded PC and SP. Of these, 8 + 146 + 131 entered on system page 50. The rest include boot and firmware activity. All had the same observed depth split. The normal firmware mapping had page 63 on top. This measures the real interrupt path on an OS or firmware stack. No production interrupt ran on an MMS stack.
* In all 23 observed RC stack loans per full run, the first instruction at 2078h with SP 20FFh showed pages 64/53/62/55. At 0038h the bytes were 01 42 5B 62 instead of CD 60 FF 40. At FF60h the bytes were FF FF FF instead of E3 ED 73. Enabling IM 1 in this mapping cannot invoke the measured firmware service. Restoring only the low vector would still leave the high proxy absent. These samples do not cover every other mapping in the transfer.

## Isolation and verification

Built observers in disposable copies of the previous emulator sources, with no synthetic requests. The factory control resets the working image to its original bytes before boot, then runs VER and DIR. The two other runs use the revised 22/48 layout, the masked transfer build and guest WIDE and SHARE clients stripped of their private IM 2 code. They exercise 15 service selectors, both BIG checks of 64,512 bytes through FCFFh, accounting, sharing, preservation and seven fault markers. Bank 0 usage stays at 512 bytes and 492 plus seven scratch bytes. The banked reservation stays at 7,552 bytes. The switcher remains 768 bytes.

During 27 marked COPY/FILL intervals per full run on each target the observer saw no interruptible instruction boundary. Four early refusals skipped the loan. In the extra input trial a host thread sent Q after the first loan marker and before the first completion. WIDE required the same character through BDOS function 1 after the workload. Both passed. RC accepted the next ACIA interrupt after the final bulk interval. This establishes deferred single-character handling only. It gives no burst, latency, NMI or physical hardware guarantee.

## Reproduction

Use the parent mmsirqstack environment, kit revision b145b9003d94af73f92cca7f73c0ab1c6be6951d, a fresh SAFE directory and unused prefixes. Run from tools/studies. The observer samples at CPU instruction boundaries. It records the old stack minimum, identifies the switch to FF00h and restoration to entry SP minus four, and checks for a matching return. The 14-byte private depth is specific to the observed route. Console timing can change counts and trace digests. Use the report to check results.

```sh
unset QUICK SPGRID MAPGRID WATER EDGE PAIR INPUT FACTORY
bash mmsnative/build.sh
FACTORY=1 bash mmsnative/run.sh natfac
bash mmsnative/run.sh natfull
INPUT=1 bash mmsnative/run.sh natkey
python3 mmsnative/report.py
```

Retain the provisional stack allowance. Before enabling production interrupts in banked transfers, qualify a route that exposes both the correct vector and handler and restores the interrupted bank state. Leaving interrupts masked risks losing serial bursts. A platform-owned interrupt bridge or narrowly timed restoration of the firmware mapping would require separate testing.
