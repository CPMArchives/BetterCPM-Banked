# Removing the extra BIOS stack word

26 December 2026. Disposable BetterCP/M Banked 1.1 builds, expanded cpmsim and RCZ80_std RomWBW 3.6.0. [Measurements](results.txt) and [previous resident design](../mmsirqresident). No changes to shipping images, code or ROM.

## Result and constraint

The RC switcher can retain both the interrupt handler and the full queue without writing a second return address to the application stack. It gives up the incoming value of A for BIOS selectors 2–24. The [public BIOS interface](../../../src/banked/public-bios.mac) takes its selector in A and describes C, BC and DE as arguments. The existing cpmsim BIOS entries already use A for selection. Do not generalize this choice to a native entry that needs A, a private hook or a later BIOS extension.

The owner retained Option A as conditional fallback, Option B as a compatibility alternative and Option C as the preferred investigation. The register-based candidate here remains experimental.

## Layout

Original Option C issued CALL from each compact BIOS adapter, popped the secondary return address and decoded the selector. A balanced SP masked the write. The new adapters use LD A,n then JR to FE16h. EXX, LD B,A and JP FD86h deliver the selector to the original handoff, leaving the ordinary argument registers in the alternate set until the firmware exchanges them back. The entire adapter path has no additional stack instruction. The original JP table is still at FD00h. Native 86h retains the shared FD78h pointer and its own routing. The existing unsupported selectors 17–24 still share the selector 17 response. Cold, warm and BDOS keep their adapters.

| RC region | Role |
|---|---|
| FDA9h–FDC0h | Selectors 2–7 |
| FDC3h–FDD8h | 22-byte ACIA receiver, including the cursor operand at FDC6h |
| FDD9h–FDFCh | Selectors 8–16 |
| FDFDh–FE00h | Native route |
| FE01h–FE11h | 16 characters and a discard byte |
| FE12h–FE15h | Unsupported entry |
| FE16h–FE1Ah | Shared handoff |

The receiver and queue remain installed between calls. The two-byte vector also serves as part of the native entry. The 41 logical bytes include that word. No application storage or queue overlay is needed on RC. The receiver uses six interrupted stack bytes including PC. The existing 22/48-byte stacks and 16-byte allowance are unchanged.

## Evidence

Three paired runs produced six boots. Each cpmsim boot uses the original cpmsim selector path and prior interrupt overlay as a control. Its synthetic timer uses the usual phase throughout. The permanent receiver is specific to the RC switcher.

| Per boot | Original RC C | RC jump candidate | cpmsim control |
|---|---:|---:|---:|
| Public selector guard words preserved | 0/230 | 230/230 | 230/230 |
| Probe calls preserving incoming A at the handoff | 230/230 | 0/230 | 0/230 |
| Live SECTRAN guard words preserved | 0/12 | 12/12 | 12/12 |
| Fixed bytes with scratch | 499 | 499 | 512 |
| Switcher bytes | 768 | 768 | 768 |
| Pinned service bytes | 7,552 | 7,552 | 7,552 |
| Application bytes verified twice | 64,512 | 64,512 | 64,512 |

* With interrupts masked, the guest temporarily redirects the handoff at FD86h on RC or FEF9h on cpmsim to capture selectors. It tests all 23 slots at 7FFFh–8002h, 8FFFh–9002h, FCFFh and FD00h, plus native 86h on RC. SP and BC, DE and HL must match after returning. The guard is A55Ah at pre-call SP minus four, below the ordinary CALL return. The control confirms the detector sees the transient stack write. Incoming A is sampled with D5h at entry. This is a handoff observation, not a BIOS output guarantee.
* After restoring the real gateway, SECTRAN runs with DE zero at the same positions plus 0102h and 0103h. It checks BC translation, SP and the guard, restoring all four test bytes. Separate calls exercise nonzero translation-table lookup and check A=FFh and HL=0 for all eight unsupported slots.
* The reporter also checks all 15 MMS selector markers, WIDE, sharing, accounting, reclamation, preservation, seven injected failure markers and 27 switcher and I comparisons per boot. It verifies the new jump destinations, queue and receiver in the RC image.
* Normal bursts delivered 96/96 on both emulators. With RC input scheduled 50 T after the operation marker, 640 T spacing delivered 24/32, with eight ACIA overruns. Both 7,680 and 73,720 T spacing delivered 32/32. The [earlier fully resident build](../mmsirqresident/results.txt) had the same adverse loss. The issue is still open.

## Limits

The experiment covers specific emulator profiles, fixed 78h RC vector, single interrupt source, selected public bulk calls and controlled bursts. The queue drains through test instrumentation. It does not qualify production console integration, every device, every possible SP, third-party hooks depending on incoming A, untested flag contracts, physical hardware or arbitrary interrupt timing. The cpmsim results do not demonstrate a permanently installed cpmsim receiver.

## Repeat

Use the parent mmsirqresident setup with prepared mmscompareirq and mmscompactirq simulators, fresh prefixes and CONTROL, EARLY, BADSNAP and QUIET initially unset. Run from tools/studies.

```sh
CONTROL=1 bash mmsirqjump/run.sh jb0
bash mmsirqjump/run.sh jb2
EARLY=1 bash mmsirqjump/run.sh jb3
python3 mmsirqjump/report.py
```

The final reporter requires all six completed boots and the expected guard changes in the original RC control.
