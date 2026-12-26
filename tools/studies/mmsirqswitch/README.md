# Receiving during the first switcher transition

26 December 2026. BetterCP/M Banked 1.1 isolated emulator study, RCZ80_std RomWBW 3.6.0 and expanded cpmsim. [Checked results](results.txt) and [conditional baseline](../mmsirqentry). No shipping code, media or ROM changes.

## What ran

The application enters FD00h at 64 T after the guest marker with SP AFFCh. At 123 T the switcher reaches FD8Ch on system page 63. That remap hides the application receiver on page 55. Enabling interrupts on the first instruction would expose the caller stack and would not keep the vector visible. The prototype starts work at the first system-side instruction. It checks the BDOS route, function 190, request page A2h and selector 4 or 5, saves SP, selects FC22h and sets up IM2. It preserves the original SP for the normal exchange. The first enabled sample is at 396 T.

Vector 78h on page 63 targets F61Bh. The handler saves AF and HL, maps the application upper page at 8000h, uses the existing cursor and FE01h queue via their aliases, then restores page 62. It uses six stack bytes including PC. The system exit disables interrupts before switching back to the caller-side mapping. The validation path resumes the queue without resetting the cursor. Test markers drain the queue. No bypass of ordinary BDOS dispatch was added.

The first prototype altered returned AF and failed NDR startup. Saving and restoring AF on the exchange stack corrected that failure. The failed build and diagnostic runs are excluded from the ten completed boots.

## Measurements

| RC profile | Enabled sample (T) | First read (T) | 640 T | 7,680 T | 73,720 T |
|---|---:|---:|---:|---:|---:|
| Validation baseline | 1,934 | 2,003 | 28/32 | 32/32 | 32/32 |
| System entry | 396 | 496 | 32/32 | 32/32 | 32/32 |
| System entry, delayed input at 1,530 T | 396 | 1,711 | 32/32 | 32/32 | 32/32 |

Each cell combines one COPY and one FILL burst. Default input starts at 50 T. The three intervals approximate 115200, 9600 and 1000 baud at 7.3728 MHz and ten bits per character. The first read advanced 1,507 T, about 204 microseconds. The 27 ordinary timed operations together took 14,525 T longer with the new path, including interrupt work. This comparison includes four extra characters.

The first fast FILL masked at 2,660 T and showed IM2 enabled again at 3,209 T. That 549 T interval leaves little margin against the 640 T spacing. Five-byte bursts scheduled at 24 T increments from 0 to 624 T across 27 operations delivered 135/135 in order. Two malformed length probes returned errors, preserved both header bytes and received one character each. Across the four candidate RC boots 124 observed first-stage interrupts returned with the original SP at RETI relative to handler entry and page 62 restored. The three ordinary guarded candidate boots preserved 81/81 caller canaries.

## Accounting and limits

The fixed MMS slot remains 492 + 7 bytes on RC and 512 on cpmsim. The application switcher is still 768 bytes. Both platforms passed two 64,512-byte probes per boot through FCFFh, all 15 service markers, RSX regression and BIOS guards. The five cpmsim boots exercise the existing timer overlay as controls only.

The RC experiment additionally uses 122 bytes at FD00h–FD79h on system page 63 and 33 at F61Bh–F63Bh on that page. Three existing instructions are redirected in place. The second segment is position independent with local relative jumps and is copied separately from the assembled blob. The 155 bytes occupy existing image padding and are outside the fixed MMS slot. Counting them against that slot would total 654 bytes. Blank bytes alone do not establish long-term ownership. Verify competing system uses, exchange and OS stack margins, nonlocal exits, RSX interception, other devices and vectors, console consumption, arbitrary request addresses and hardware timing before production. Assumes serialized entry, IM1 disabled initially, a known page 62 mapping and no nested interrupt. No claim of continuous lossless input.

## Repeat

Use the prepared parent environment in tools/studies with fresh prefixes, no inherited study controls and the simulators required by mmsirqentry. The instrumented emulator samples instruction fetches and uses the parent's ACIA injection. Times are relative to the WIDE marker.

```sh
bash mmsirqswitch/build.sh
BASELINE=1 bash mmsirqswitch/run.sh ig0
bash mmsirqswitch/run.sh ig1
START_T=1530 bash mmsirqswitch/run.sh ig2
BADREQ=1 bash mmsirqswitch/run.sh igb
SWPHASE=1 bash mmsirqswitch/run.sh igp
python3 mmsirqswitch/report.py
```
