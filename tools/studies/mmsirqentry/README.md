# Pre-validation receive timing

26 December 2026. Isolated BetterCP/M Banked 1.1 experiments on RCZ80_std RomWBW 3.6.0 and expanded cpmsim. [Checked output](results.txt) and [revised Option C](../mmsirqjump).

## Finding

Enable the RC receiver after switching to a trusted stack and before full parsing for the experimental A2h request page, selectors 4 and 5. This improves early reception. The first two bytes of each fastest burst still disappear upstream. Activation before stack preparation is unqualified. Keep this variant experimental.

| RC trial | First observed IM2 enabled (T) | First read (T) | 640 T | 7,680 T | 73,720 T |
|---|---:|---:|---:|---:|---:|
| After validation | 3,003 | 3,072 | 24/32 | 32/32 | 32/32 |
| Before validation | 1,934 | 2,003 | 28/32 | 32/32 | 32/32 |
| Before validation, input starts at 40,000 T | 1,934 | 40,109 | 32/32 | 32/32 | 32/32 |

Each column pairs one 16-character FILL burst and one COPY burst. Time starts at the guest marker, with the early sender scheduled at 50 T. Nominal rates at 7.3728 MHz with ten bits per character are approximately 115200, 9600 and 1000 baud. The emulator schedules at instruction boundaries. The first read advanced by 1,069 T, about 145 microseconds.

In the first early FILL, CALL 5 reached page zero at 54 T with SP AFFCh. ACIA arrivals were at 147, 807 and 1,468 T. The MMS entry at 206Dh ran at 1,736 T with SP FD55h. The validation SP was 20FFh at 1,770 T. The first read returned C. Even instantaneous service at 206Dh could not recover A or B. A follow-up would need to examine earlier firmware and BIOS routing, stack and mapping ownership, and preservation of RSX dispatch.

## Integrity and limits

The RC switcher still holds the 22-byte handler and 16-character queue plus discard byte. The receiver uses six bytes including PC. The old parser's extra PUSH BC could consume eight bytes with nested calls. The experiment saves BC in a patched immediate operand, requiring writable, non-reentrant code. The observed enabled parse depth reached six bytes. A separate test substitutes a padded handler in guest scratch at B900h and restores the resident entry afterward. Its seven pushes plus PC reached 20E9h at 3,147 T in the 2,350 T trial and a minimum of 20EBh in the 2,500 T trial. The former exactly fills the 22-byte validation stack. The 48-byte service stack is unchanged. No nesting or NMI qualification.

The three ordinary RC boots preserved all 81 six-byte canaries at AFF6h–AFFBh below the CALL 5 return. The rejection boot injected one character each during invalid lengths 0 and 1 for selectors 4 and 5. Both returned nonzero, preserved their two-byte headers and passed the snapshot and I checks. Observed IM2 enabled at refusal changed to IM1 disabled before return. This fixture enters in IM1 with interrupts disabled. It does not establish arbitrary interrupt-state preservation.

All twelve boots exercised all 15 selectors, BIOS guards, SECTRAN and two 64,512-byte checks through FCFFh per boot. Same parent layout with 768-byte switcher, 7,552 pinned bytes and fixed MMS usage of 492 + 7 bytes on RC and 512 on cpmsim. The six cpmsim boots use the existing timer overlay as regression controls. They do not exercise the RC ACIA. The rejection boot replaces regular RC bursts with its two injections. Queue observation uses test instrumentation. Only the selected vector 78h, test page, timings and emulator profiles were exercised. Physical devices, concurrent interrupt sources, arbitrary application stacks and production console delivery remain open.

## Repeat

From tools/studies use the prepared simulators and environment of mmsirqjump. Start with fresh prefixes and all optional controls unset. The observer uses build-specific addresses. The reporter checks completed boot logs and expected losses.

```sh
bash mmsirqentry/build.sh
LATE=1 bash mmsirqentry/run.sh ie0
bash mmsirqentry/run.sh ie1
START_T=40000 bash mmsirqentry/run.sh ie2
BADREQ=1 START_T=2040 bash mmsirqentry/run.sh irb
PADDED=1 START_T=2350 bash mmsirqentry/run.sh irs
PADDED=1 START_T=2500 bash mmsirqentry/run.sh irt
python3 mmsirqentry/report.py
```
