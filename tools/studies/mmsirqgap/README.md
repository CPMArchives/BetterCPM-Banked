# RC63 interrupt handoff timing

26 December 2026 · BetterCP/M Banked 1.1 · RCZ80_std 3.6.0 and expanded cpmsim emulators · [Checked results](results.txt) · [Layout](../mmsirqspace)

## Comparison

The historical metric starts at the DI instruction fetch and ends at the first fetch with IFF1 set after EI. Interrupt acceptance also requires completion of the instruction immediately after EI. The second column of timings adds its instruction cost. Neither figure includes the interrupt acknowledge and peripheral read.

| RC return path | DI to enabled sample | Through EI delay instruction | Remaining from 640 T |
|---|---:|---:|---:|
| Prior | 549 T | 559 T | 81 T |
| Later DI | 320 T | 330 T | 310 T |
| Later DI and earlier EI | 256 T | 263 T | 377 T |

The final variant saves 293 T on the original metric, 53.4%. At 7.3728 MHz the 263 T interval is about 35.7 microseconds. The 640 T comparison assumes 115200 baud and ten bits per character. The remaining time is not a guarantee of worst-case service.

The original and later-DI paths execute JP RUNAPI after EI (10 T). The final path executes LD A,1 (7 T). In the directed trial gyd the DI fetch was at 2037 T, IFF1 at 2293 T, first handler fetch at 2319 T and ACIA read at 2359 T. The last includes the 19 T IM2 acknowledge/vector sequence and 40 T to the read following the EI delay instruction. Thus this pending-character example used 322 T from DI to read.

## What changed

The system receiver stays active through ordinary return routing and lower-page restoration on the exchange stack. The original caller SP goes straight to TRIAL. The normal save skips overwriting it on an armed entry. The unarmed path still restores SP during RESUME. The new F56Dh jump routes the final page load through the existing reserved area. The flag is cleared before DI. The system receiver does not use that flag. The application return words at FD53h and FD55h remain masked. The final remap and IM1 restoration still occur under DI.

The second variant enters on the protected validation stack, rechecks the A2h page and COPY/FILL selector, saves I and enables IM2. Only then does it set ARMED and save the caller SP carried in alternate HL. The ISR preserves AF and HL without consulting that bookkeeping. Mapped return has already saved its SP and proceeds separately to RUNAPI. The old five padding bytes no longer execute. The banked template moves from 158Eh to 1591h, within the existing limit. The fixed slot stays at 492 + 7 bytes on RC and 512 on cpmsim. Both permanent system slots retain their dimensions, including an identical 33-byte receiver. The writable I operand and flag move to FD6Ah and FD77h. The 768-byte application switcher and 63K TPA are unchanged.

## Results and limitations

Eight paired runs completed. cpmsim retained its existing timer control throughout. On RC the baseline and intermediate each produced 27 timed handoffs. All 164 final-variant handoffs measured 256 T. The final runs included 29 with two malformed requests, one COLD and reinstall run, two directed phases and 27 staggered bursts. Seventeen interrupts occurred between EI and the ARMED store. The six final RC runs delivered 521/521 characters (four sets of 96, 135 staggered and two rejection probes). The common fastest burst peak from sender injection to read was 651 T originally and 418 T in both revised paths. The shorter masked interval improves available timing margin even where that peak did not change.

The reporter checks the prior service, stack guard, I restoration, BIOS, RSX and 64,512-byte tests. It checks page 63 installation and later writes in the monitored ranges. Only the selected calls and serial source were timed. The timing assumptions require the same register preservation, no nested handler, no dependency on partially saved state and no intervening nonlocal exit. Physical hardware, production console consumption, NMIs and other devices remain outside this test. This study changes disposable builds only.

## Repeat

Use the mmsirqspace setup, including its generated build/rc.sh and ch375.h. Start in tools/studies with clean prefixes and no inherited study options.

```sh
bash mmsirqgap/build.sh
PRIOR=1 bash mmsirqgap/run.sh gy0
LATEONLY=1 bash mmsirqgap/run.sh gy1
bash mmsirqgap/run.sh gy2
RESTART=1 bash mmsirqgap/run.sh gyr
BADREQ=1 bash mmsirqgap/run.sh gyb
SWPHASE=1 bash mmsirqgap/run.sh gys
START_T=2037 bash mmsirqgap/run.sh gyd
START_T=1890 bash mmsirqgap/run.sh gye
python3 mmsirqgap/report.py
```
