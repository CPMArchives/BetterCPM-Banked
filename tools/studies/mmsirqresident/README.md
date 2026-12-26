# Continuous common placement of the RCZ80 interrupt receiver

26 December 2026. Private BetterCP/M Banked 1.1 tests on expanded emulators. [Checked results](results.txt). [Conditional overlay baseline](../mmsirqfit). No production changes or firmware edits.

## Finding

The RomWBW application switcher can hold the receiver, its vector and the queue throughout the session. The fully resident experiment changes the stack requirement of BIOS entries. A second implementation preserves BIOS entry depth with temporary queue storage. Both leave the receiver installed. The driver selects IM 2 only for the tested A2h-page bulk calls. Neither is an always-enabled interrupt service.

| RCZ80_std 3.6.0 | Prior overlay | Resident, temporary queue | Fully resident |
|---|---:|---:|---:|
| Early 640 T delivery | 14/32 | 19/32 | 24/32 |
| First early FILL ACIA read, T from marker | 6,168 | 4,472 | 3,084 |
| Early 7,680 T and 73,720 T | 32/32 each | 32/32 each | 32/32 each |
| Ordinary bursts | 96/96 | 96/96 | 96/96 |
| Extra caller stack on BIOS selectors 2–24 | 0 | 0 | 2 bytes |
| Banked bytes starting at 1E07h | 205 | 112 | 44 |

Ordinary and early RC input starts at nominal offsets 40,000 and 50 T from the marker before the call. Each gap represents one 16-byte FILL and one 16-byte COPY burst. The fastest gap corresponds to 115,200 baud at 7.3728 MHz and ten bits per character. Lost bytes match ACIA overruns. Peaks in the results count surviving characters. Transfer totals exclude BIOS decoder overhead outside the markers. Neither approach eliminates the masked entry interval.

## Layout

* Both RC images preserve the public JP addresses at FD00h and firmware handoff FD86h. The FD78h native entry becomes JP FDFDh. Its first two bytes C3 FD also supply the IM 2 pointer to FDC3h for vector 78h with I=FDh. The existing 48-byte stack moves to FD48h–FD77h. The receiver pushes AF and HL, totaling six interrupted bytes with PC, inside the 16-byte non-nested allowance. Validation remains 22 bytes.
* Both layouts share selector 17 for entries 17–24 after checking the stock dispatcher subtracts 2, rejects offsets at least 15 and returns HL=0 and A=FFh. This assumes no observer depends on distinct internal IDs or private entry addresses. New extended BIOS functions would need new routing.
* Fully resident (kp2/kp3) uses three-byte CALL stubs, a decoder that pops their return address to derive the selector and a separate native 86h route. The CALL transiently writes two bytes below the caller's SP even though the decoder balances SP before heading to FD86h. BDOS, cold and warm entries keep their old adapters. The receiver uses FDC3h–FDC5h and FDDEh–FDF2h, 24 bytes. FE01h–FE11h hold 16 characters and one discard byte. The low operand at FDE0h advances until the discard position. The shared vector adds two logical bytes, for 43 including the dual-use word. Installing this route changes code within the 768 bytes, without expanding the boundary.
* Direct (kn2/kn3) uses register and jump adapters. Its 22-byte handler starts at FDC3h. It saves and restores FD37h–FD47h for the queue and discard byte. The cursor at FDC6h is reset for each tested call. Activation follows the queue save. This costs input time but avoids the extra BIOS stack requirement.
* The queue consumer in both builds emits instrumentation before the call returns. Overflow beyond 16 characters, full console integration, unexpected vectors, physical bus behavior, nested interrupts, reset/reinstallation, arbitrary stack boundaries and abnormal exits need additional work. The firmware profile must deliver 78h and the ACIA must be the only active source for this handler. No claim of physical platform compatibility follows.

## Tests and failures

A candidate using FFD0h failed during WIDE. A guest snapshot found FFD8h–FFEBh differed from the image, so the final designs avoid this area. Earlier CALL layouts also failed a routing probe despite successful console delivery. The final layout separates the decoder from the native route and the queue. The checker requires both the routing marker and the actual sequence.

The WIDE probe temporarily substitutes a selector capture at FD86h, calls BIOS selectors 2–24 and the native FD78h route, then restores the original entry before transfers. This validates the selector reaching the handoff. It does not exercise every device function or verify every register. Ordinary boot, BIG and the regression programs run through the real gateway. The snapshot checks cover FD10h–FD7Fh, FDFFh–FE00h, B000h–B2FFh and I on return. They exclude the intentional cursor and queue changes. All 216 comparisons across eight final boots matched. The consumer and receiver are exercised through 27 marked intervals per boot. Each boot checks 15 MMS selectors, RSX operation, preservation, reclamation, accounting, sharing and BIG twice at 64,512 bytes through FCFFh.

cpmsim is a repeated overlay control using the earlier synthetic timer at ordinary timing. Its FFh pointer at FDFFh–FE00h conflicts with the allocation view, and FEFFh–FF00h is live switcher code. The RC layout is specific to its selector addresses. No permanent cpmsim placement is claimed. Native cpmsim polls without this timer. The fixed slot stayed 512 bytes on cpmsim and 492 plus seven scratch on RC. Both retained the 7,552-byte pinned reservation.

## Repeat

Use the mmsirqfit environment, including the mmscompareirq and mmscompactirq simulator builds. Start with DIRECT, EARLY, BADSNAP and QUIET unset. From tools/studies with unused prefixes run

```sh
bash mmsirqresident/run.sh kp2
EARLY=1 bash mmsirqresident/run.sh kp3
DIRECT=1 bash mmsirqresident/run.sh kn2
DIRECT=1 EARLY=1 bash mmsirqresident/run.sh kn3
python3 mmsirqresident/report.py
```

The resident generator rewrites the disposable RC runner and guest. The direct generator replaces only the relevant parts before executing that runner. The report checks each completed boot independently of the parallel launcher.
