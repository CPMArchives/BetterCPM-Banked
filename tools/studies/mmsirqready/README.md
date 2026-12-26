# Completing RC63 bookkeeping before the second-stage EI

26 December 2026. Isolated BetterCP/M Banked 1.1, expanded cpmsim and RCZ80_std RomWBW 3.6.0 emulators. [Checked results](results.txt) and [conditional baseline](../mmsirqgap). Production sources, firmware and distributed media unchanged.

## Which state is complete?

| RC variant | DI to first enabled fetch | Including EI delay | Fixed MMS bytes | State still to save |
|---|---:|---:|---:|---|
| Conditional baseline | 256 T | 263 T | 499 | ARMED, SP, IX, IY |
| Repeat eligibility checks | 300 T | 304 T | 499 | IX, IY |
| Use switcher flag | 251 T | 255 T | 499 | IX, IY |
| Also save IX and IY during DI | 291 T | 295 T | 499 | None of these |
| Save SP, IX and IY before DI | 227 T | 231 T | 511 | None of these |

The baseline uses a seven-T instruction after EI. The candidates use a four-T NOP. The first enabled fetch measures IFF1, before the delay instruction completes. The final interval to interrupt eligibility is 231 T, about 31.3 microseconds at 7.3728 MHz. It excludes acknowledgement and I/O. In rpa, DI was fetched at 2183 T, EI at 2406 T, NOP at 2410 T, the receiver at 2433 T and the ACIA read at 2473 T.

## Mechanism and costs

The page-63 return decrements a one-or-zero flag. Its Z result survives through the return path in alternate AF after FD92h. The normal API briefly exchanges AF to test that bit, restoring AF on either route. The separate mapped path still saves its own SP. Full request validation remains in RUNAPI. This is a private dependency on the exact switcher and the absence of intervening flag changes or redirected requests.

In the final variant the installed BDOS hook calls 57ECh while the original caller SP is in HL. The 12-byte routine maps page 64 at the bottom, calls 1E36h to save HL and both index registers, restores page 50 and returns. During this work the page-63 receiver remains interruptible. It uses the middle window and does not consume MMS saved state. The later handoff uses the validation stack and commits OLDI and ARMED before EI. It skips the original eight bytes of ordinary IX/IY saves. Thus the second handler sees complete state. This does not guarantee atomic saves against the first handler.

The base 492 bytes, 12 at 57EC–57F7 and seven scratch bytes at 57F9–57FF total 511. Only 57F8 remains free. The ordinary BDOS patch grows from 20 to 23 bytes in its separate 24-byte slot. The banked helper grows from 47 to 59 bytes. The permanent 122- and 33-byte system reservations and 768-byte application switcher are unchanged. cpmsim retains its 512-byte control.

The standard timed workload rose from 317,652,934 T to 317,653,933 T over 27 calls, averaging 37 T more per call. Peak sender-to-read delay for the standard fastest bursts remained 418 T. The extra mapping improves the masked interval while increasing whole-call work. The flag-only alternative took 317,651,719 T.

## Evidence and limits

Seventeen paired runs completed. cpmsim provides regression controls only. The reporter verifies all 15 selector markers, the two 64,512-byte probes per boot (three on restart runs), stack and BIOS guards, status, switch contents and monitored system writes. It also reads the actual page-64 save locations at the opcode fetch before EI executes. The extended observer and witness client vary I, IX and IY across 27 calls and check restoration. The initial witness fixture exceeded a relative branch range and was changed to an absolute jump before qualification.

The final six RC profiles comprise three regular 96-character schedules, a 135-character staggered sweep, two injected characters on rejected requests and a quiet A3h negative control. All 425 injected characters were received. All 137 armed calls showed the five expected state values at EI. Twenty interrupted at first eligibility. Four system interrupts ran while page 64 was temporarily mapped during the sweep. Lowest sampled bank-zero SP was 6FF4h. The separate 27 A3h calls stayed masked. COLD explicitly reinstalls MMS.

These results cover the test A2h selectors and selected timings. The saving path depends on the actual caller IX/IY being live at the hook, the current bank assignments, the stack budget and a non-reentrant first receiver. Other firmware, hardware timing, NMIs, nonlocal exits and arbitrary RSX redirection remain unqualified. The emitter and observer use build-specific addresses.

## Repeat

Start in tools/studies with the mmsirqgap emulator setup already built, fresh prefixes and no inherited options. Keep the assignments local to each command.

```sh
bash mmsirqready/build.sh
CONTROLREADY=1 bash mmsirqready/run.sh rz0
RECHECK=1 bash mmsirqready/run.sh rz1
bash mmsirqready/run.sh rz2
RESTART=1 bash mmsirqready/run.sh rzr
BADREQ=1 bash mmsirqready/run.sh rzb
SWPHASE=1 bash mmsirqready/run.sh rzs
START_T=2037 bash mmsirqready/run.sh rzd
START_T=1890 bash mmsirqready/run.sh rze
INDEXREADY=1 WITNESS=1 START_T=2037 bash mmsirqready/run.sh rxi
WITNESS=1 SWPHASE=1 bash mmsirqready/run.sh rxw
WITNESS=1 UNARMED=1 QUIET=1 bash mmsirqready/run.sh rxu
ADVANCE=1 WITNESS=1 START_T=2130 bash mmsirqready/run.sh rpa
ADVANCE=1 WITNESS=1 SWPHASE=1 bash mmsirqready/run.sh rps
ADVANCE=1 bash mmsirqready/run.sh rp0
ADVANCE=1 RESTART=1 bash mmsirqready/run.sh rpr
ADVANCE=1 BADREQ=1 bash mmsirqready/run.sh rpb
ADVANCE=1 UNARMED=1 WITNESS=1 QUIET=1 bash mmsirqready/run.sh rpu
python3 mmsirqready/report.py
```
