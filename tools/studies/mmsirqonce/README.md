# One transition into MMS on RC63

26 December 2026. Isolated BetterCP/M Banked 1.1. [Checked output](results.txt) and [pre-save comparison](../mmsirqready). Expanded cpmsim is an unchanged regression control. The modified path runs on emulated RCZ80_std RomWBW 3.6.0. Firmware, production sources and shipped images are unchanged.

| RC profile | DI to enabled fetch | Through EI delay | MMS fixed | Dispatch slot | Banked IRQ helper | 27 calls in T |
|---|---:|---:|---:|---:|---:|---:|
| q00 temporary mapping | 227 T | 231 T | 511 | 23 | 59 | 317,653,933 |
| q01 full slot | 205 T | 209 T | 512 | 11 | 96 | 317,648,182 |
| q02 compact | 205 T | 209 T | 506 | 24 | 92 | 317,648,452 |

The compact path saves 203 T per call averaged over this workload. The full slot saves 213 T. These totals include bulk transfer work. The 209 T interval to eligibility is about 28.35 microseconds at 7.3728 MHz and excludes interrupt acknowledgement and I/O. The standard fastest burst still peaked at 418 T from injection to read.

## What changed

The host observer follows writes to the low-page register for the first 5,200 T of each measured call. The baseline goes from application page 52 to OS 50, MMS 64, OS 50, application 52 and MMS 64. Both candidates select 50 and then 64 directly. A few short calls also return to 52 inside the trace window.

The disposable image redirects the OS return at 4028h after index register restoration. Function 190 leaves a marker. The compact build places the marker at 13FFh and the return check at 13F1h, initially a jump to FB5Bh before installation. Once installed, an ordinary return executes LD A,(nn), OR A and JP Z for an additional 27 T by instruction count. The full-slot version keeps that check in the resident area. Neither variant measures general application throughput.

The marked return clears the marker, selects page 64 and saves the caller SP, IX and IY there. The helper restores the exchange path and skips the redundant low-page select. OLDI and ARMED are in place before the second-stage EI. The early system handler remains live during the saves. It must preserve working state and tolerate partially written values.

Compact fixed usage is 492 plus seven code bytes at 57ECh and seven scratch bytes at 57F9h. The 24-byte dispatch patch is separate. cpmsim uses 512 fixed bytes. RC retains the 122- and 33-byte system reservations and 768-byte application switcher.

## Test coverage and limits

Eight paired boots passed all 15 service markers, 64,512-byte TPA probes, BIOS guard checks, SECTRAN and the inherited ABI checks. The six compact RC profiles include COLD with reinstallation, rejected requests, varying I/IX/IY witnesses and a disabled A3h control. All 137 armed entries showed the expected five saved values by EI. Seventeen took an interrupt at first eligibility. All 425 scheduled characters arrived. The other 27 requests stayed masked. The observer saw 22 system handler entries with page 64 selected across these profiles.

The shared marker assumes one outstanding dispatch. Before adopting this path exercise aborted returns, intervening RSXs, nested calls, stale markers and ordinary return register semantics including A and flags. The active branch depends on fixed addresses and page assignments. These trials do not qualify physical hardware, NMIs or other firmware builds.

## Reproduction

Use the mmsirqready prerequisites including its built emulator scripts. Run from tools/studies with fresh prefixes and no inherited study overrides. The reporter checks both boots per prefix.

```sh
bash mmsirqonce/build.sh
OLDPATH=1 bash mmsirqonce/run.sh q00
FULLSLOT=1 bash mmsirqonce/run.sh q01
bash mmsirqonce/run.sh q02
RESTART=1 bash mmsirqonce/run.sh q0r
BADREQ=1 bash mmsirqonce/run.sh q0b
WITNESS=1 SWPHASE=1 bash mmsirqonce/run.sh q0s
WITNESS=1 START_T=1952 bash mmsirqonce/run.sh q0a
UNARMED=1 WITNESS=1 QUIET=1 bash mmsirqonce/run.sh q0u
python3 mmsirqonce/report.py
```
