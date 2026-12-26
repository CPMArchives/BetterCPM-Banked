# Console service during banked COPY and FILL

Isolated BetterCP/M Banked 1.1 study, 26 December 2026. No production source, firmware or shipping image changes. See [measurements and trace hashes](results.txt), [prior native handler observations](../mmsnative) and [stack tests](../mmsirqstack).

## Results

Each cell counts delivered characters out of 32 at that spacing. Quiet cost compares summed guest T-states for the same 27 marked operations against masked execution on that platform. The interval ends before client drain.

| Target and route | 640 T | 7,680 T | 73,720 T | Quiet cost | Peak observed service delay in T |
|---|---:|---:|---:|---:|---:|
| cpmsim deferred polling |32|32|32|baseline|after transfer|
| cpmsim periodic polling |32|32|32|1.844%|12,720|
| cpmsim synthetic timer bridge |32|32|32|0.204%|69,171|
| RomWBW masked |2|2|2|baseline|38,917,129|
| RomWBW periodic restoration |7|28|32|1.279%|11,046|
| RomWBW ACIA bridge |32|32|32|0.000413%|131|

Delay runs from the emulator send event to ACIA data read on RC or the post-enqueue marker on cpmsim for surviving bytes only. Differences in sampling, host buffering and endpoints preclude a direct CPU comparison. These are observations at fixed phases, with no guaranteed latency bound. Quiet RC bridge delta was 1,311 T. With bursts, totals were 317,609,665 masked, 321,749,614 periodic and 317,631,904 bridge. Overrun counts exactly accounted for all RC losses. At 7,680 T periodic FILL preserved 16 and COPY preserved 12. Success of the MMS data checks alone would have concealed the losses.

## Method and boundaries

* Deliver A through P starting 40,000 T into each of the first three FILL and first three COPY intervals. Spacings approximate 115,200, 9,600 and 1,000 baud at 7.3728 MHz and ten bits per character. The virtual devices sample at emulator boundaries. Different operation lengths and a single start phase limit extrapolation. Repeat without traffic.
* The masked control drains through BDOS after the operation. Periodic mode substitutes a CALL for the three-byte load at IOLOOP, replays the load and removes the hook on exit. A loop check corresponds to a chunk of up to 128 bytes or a terminal check. It is not a fixed time interval. On RC, pending ACIA input triggers a temporary SP change, low page 50 and saved 0038h vector, top page 63 and an EI/NOP/DI window for normal firmware. The stub restores the transfer mapping and SP. cpmsim has no equivalent proxy to restore and polls ports 0/1 directly.
* The bridge runs in the common window under IM 2, using the interruptible bulk build. It reads ACIA ports 80h/81h directly on RC. cpmsim uses an experimental tick every 73,720 T to poll, unlike its production configuration. Both enqueue to the test client. The client reports the queue in order and then checks native BDOS input. This measures eventual delivery to the test consumer. It does not implement the production console interface.
* Per boot the reporter checks all 15 service selectors at least four times, WIDE, SHARE, accounting, reclamation, preservation and fault markers, and two BIG passes of 64,512 bytes through FCFFh. The stacks are 22 and 48 bytes, with an allowance of 16 interrupted bytes including PC for one maskable interrupt. Bridge PC, AF and HL consume six bytes. The earlier adverse stack tests are separate. This study does not repeat the high-water sweep.

## Placement is unresolved

Fixed MMS occupies 512 bytes on cpmsim and 492 plus seven scratch bytes on RC. The inherited 768-byte switcher and 7,552-byte banked reservation were unchanged. Helper sizes were 247 and 255 bytes. The clients temporarily use their own TPA while mapped, so BIG proves capacity between programs only.

* The bridge uses a 257-byte vector table at B000h, 29 bytes at B1B1h including instrumentation and 17 bytes for a count and the maximum test burst at B280h. That is 303 bytes in separate locations before installation and drain logic. This prototype has no queue bound check and must only run with the controlled feeder.
* Periodic mode uses a 58-byte test installer at B300h. cpmsim adds a 30-byte routine and the same queue. RC adds 84 bytes, six saved bytes at B270h and a temporary stack below B400h. Firmware uses its own stack after entry. These are assembled study sizes, not final linker budgets.
* Qualify a platform-owned RC receiver with bounded buffering, a real consumer, safe interrupt handoff and permanent placement before adoption. Check other interrupt sources, pre-existing queued input, long streams, shifted arrival phases and other ROMs. A faster firmware checkpoint remains possible. For cpmsim the polled control already preserved these bursts. Periodic polling improved responsiveness at measurable CPU cost. No synthetic tick is needed for the control.

## Repeat

Use the parent mmsirqstack environment and prepared widebin emulator sources, EmulatorKit b145b9003d94af73f92cca7f73c0ab1c6be6951d, fresh working directories and SAFE log directory. From tools/studies with QUIET initially unset run the following commands. The reporter requires all twelve completed boots.

```sh
bash mmscompareirq/build.sh
bash mmscompareirq/run.sh cb0 base
bash mmscompareirq/run.sh cp1x period
bash mmscompareirq/run.sh ci0 bridge
QUIET=1 bash mmscompareirq/run.sh cq0 base
QUIET=1 bash mmscompareirq/run.sh cq1 period
QUIET=1 bash mmscompareirq/run.sh cq2 bridge
python3 mmscompareirq/report.py
```
