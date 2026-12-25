# Q9 single-scan responsiveness

The isolated [owner survey](../mmsowners/README.md) delayed input on both profiles. The RC2014 ACIA also lost 15 of 16 characters. This qualifies the cost of the existing DI test convention. The caller disables maskable interrupts. A single serialized traversal does not inherently require DI.

| Profile | Objects | Single-key report ms | Key wait ms | Burst report ms | Burst read | 10 ms requests per report | ISR during / after |
|---|---:|---:|---:|---:|---|---:|---|
| cpmsim | 1,024 | 173.948 | 168.448 | 172.418 | A through P | 17 | 0 / 1 |
| cpmsim | 4,590 | 749.571 | 744.071 | 748.040 | A through P | 74 | 0 / 1 |
| RomWBW | 1,024 | 155.562 | 150.067 | 154.348 | P, overrun | 15 | 0 / 1 |
| RomWBW | 4,590 | 668.470 | 662.975 | 667.256 | P, overrun | 66 | 0 / 1 |

Times use a common 7.372 MHz conversion of guest T-states. A key arrived about 5.51 ms into each report. Intervals include clearing the transient 1 KiB array and checking guards. The second report at each occupancy followed the first without rebuilding the fixture. Small timing differences cannot be attributed to typing. These are sample intervals, with no worst-case guarantee.

## Controls and boundaries

A transient client temporarily installed an IM 1 handler at the normal caller mapping, restored the vector bytes and returned under DI. It ran both an interrupt-enabled polling loop and the unchanged single REPORT under DI. After each interval the client enabled interrupts and drained input. The two roughly 298 ms controls on each profile captured A and A through P respectively, without overrun, and serviced all 29 scheduled requests per control. Key latency to guest echo marker was 97 T on cpmsim and 164 T on RC. No display rendering is timed. Each of two boot cycles gave the same outcomes.

The emulator synchronizes with a feeder through private FIFOs. The feeder writes the terminal master starting at 40,640 T and then every 640 T, approximately 115,200 baud at ten bits per byte. The checker allows under 100 T delivery scheduling slip. Native input paths remain in use. cpmsim ports 0/1 poll a host PTY. Port 5 also returned the expected file-backed AUX sequence across both cycles, including EOF and reopen. This provides no independent live UART qualification. RomWBW 3.6.0 RCZ80_std listed ACIA0 as its sole character device. The test reads ports 80h/81h and observes status bit 5 before reading. EmulatorKit acia.c replaces unread data on overrun. Console and serial share that device. No transmit throughput, hardware flow control or separate serial channel was exercised.

The test injects an interrupt every 73,720 T while active. It drives cpmsim's int_timer handler directly instead of relying on host SIGALRM time and asserts a synthetic latched INT through libz80 on RC. Scheduling slip was below 320 T. The transient ISR checks receive status and acknowledges the probe. A single pending interrupt retains no elapsed tick count. No claim about a running OS clock, RTC drift, independent hardware counters or the behavior of a production ISR follows. No EI inside the bank switch was attempted. The contrast measures the combined effect of DI and absence of polling.

Early harness trials exposed an unserviced ACIA interrupt loop and a misplaced client exit label. The final handler services receive data and the exit jumps past it. Input initially coincided with cpmsim's block clear and bunched up. Moving the schedule inside the traversal and checking event timestamps resolved that artifact.

## Verification and replay

Fixed slot 512 bytes cpmsim and 492 plus 7 scratch bytes RC. Banked services 2,997 and 2,998 bytes respectively. No permanent timer, receive queue or owner counter added. Four BIG loads per profile reached FCFFh from 0100h, 64,512 bytes. Six MMS passes per profile. The parent checker verifies report fixtures after the paired calls, guard checks on each call and identical cycle totals. Its 225 and 227 outer intervals now include multiple trials. Use the inner events here for scan timing. Disposable 8 MiB emulator extensions, XSUB disabled and original ROM hash checked. No release image changes.

From tools/studies in a disposable copy with the parent study environment, assembler and emulator prerequisites, run with assertions enabled.

~~~sh
set -e
bash mmspause/make.sh pausebin4
bash mmspause/test.sh cp single e
bash mmspause/test.sh rc single e
python3 mmspause/check.py e
~~~

[cp trace](cp.events) and [RC trace](rc.events) give event and elapsed T. Markers 180–185 open trials 0–5, 186 ends the interval and 187 ends draining. Marker 188 acknowledges pending timer work, 189 signals overrun and 190 is an ISR without a pending tick. Other numeric data are guest bytes. [Results](results.txt) columns are platform, cycle, trial, duration T, ms, input, overrun count, scheduled ticks, tick acknowledgments, other ISR entries, first receive delay T from first injection and first timer delay T. Trials 0/1 are controls, 2/3 use 1,024 objects and 4/5 use 4,590. Even trials send A and odd trials send A through P.

For a future experiment, preserve one stable owner view while servicing input and timer work at verified safe points. The prior batch timing alone cannot guarantee reception. Even one page can take many character times. Any mid-scan interrupt path must protect the active mapping, stack and switcher workspace and prevent MMS reentry.
