# Single-command bank copy and simulated task-image exchange

[Results and intervals](RESULTS.md) · [Earlier 128-byte device](../mmsdma/README.md)

The question was whether expanded cpmsim can transfer a 32 KiB bank per command and what that saves when changing application images. The answer depends on the modeled transfer cost. This study times the memory component only. The 63 KiB active region is real guest memory. The task identities and saved slots are fixtures.

## Device and control

The disposable build extends the previous synchronous device for a Z80 test driver in bank 4. Ports 32–35 take the little-endian expanded unit and a peer address. Port 36 starts a command and returns status on input. Commands 0 and 1 restore and save the TPA respectively. Command 2 copies between expanded banks and interprets the peer as a second physical unit. The optional port 37 sets the count in 128-byte units. Zero encodes 256 units. Omission retains the single-record operation. A command consumes the configuration. A single command still takes several OUT instructions and a status read.

Both drivers use the same emulator, timing markers and precomputed physical ranges. The record control issues the same five-port setup per 128 bytes with the same expanded target permissions as the bulk driver. The earlier unmodified device only accepted STAGE or a 4 KiB common window. Comparing directly against its high-level MMS timings would mix service overhead with command size. Neither driver performs allocation or object lookup during the timed interval.

The host rejects spans across a 32 KiB expanded bank or the 9000h private/common boundary, page zero, upper switcher memory, invalid opcodes and same-bank expanded copies. A guest selecting bank 4 is not authenticated. The driver assumes exclusive scratch banks, protection off and interrupts disabled. There is no runtime discovery or production access policy.

## Test layout

A disposable COM copies the driver through 9000h into bank 4 and runs it with SP at 8000h. The bulk driver occupies 337 bytes there. The boot test keeps the earlier 480-byte kernel, 79-byte overlay and 1894-byte storage image, with XSUB displaced. The fixture consumes extra scratch memory. These figures do not establish that a complete task switcher fits those budgets.

| Active addresses | Physical backing | Bytes | Expanded slot per task |
|---|---|---:|---|
| 0100h–80FFh | Application bank 1 | 32768 | First page |
| 8100h–8FFFh | Application bank 1 | 3840 | Second page |
| 9000h–FCFFh | Common memory | 27904 | Third page |

Each task uses three deliberately separate test pages to isolate boundaries. Only 64512 bytes are copied per leg. A production allocator could pack the two shorter pieces into one page with separate offsets. The six commands reflect this particular split and interface. A mapper that retained private banks per task could avoid moving some of this data.

## Correctness

The host seeds different deterministic images, captures the original COM and checks expected data outside timed intervals. The guest issues all timed commands. The independent bank test copies expanded page 6 to 7 and compares all 32768 bytes. The image test saves A and restores B, then modifies every byte of B outside the timer, saves modified B and restores A. Assertions check the active image and both saved slots on each leg, unused tails, page zero and FD00h–FFFFh. The original COM is then restored for return to the OS. Six invalid commands per cycle must fail. Three fresh boots per configuration each exercise two cycles separated by COLD. The harness also runs the earlier service tests, storage commands and BIG through FCFFh. This replaces the earlier page probe with the switch test.

## Interpreting the figures

One switch moves 129024 bytes. Markers 222, 224 and 226 close the bank, outbound and return measurements. Marker 228 ends the rejection checks. Guest times remove 18 T-states for instrumentation. With no extra waits, bulk saves 193158 guest T-states per switch. Charging six T-states per byte adds 774144 to both paths. This charge only changes emulated time. The host interval includes emulator dispatch, timer calls and logging. Instrumentation per copy favors fewer commands, so host ratios are indicative. No interrupt service, CPU register or page-zero context exchange, console redraw, scheduling, disk state, live application resume or concurrent DMA is included.

## Reproduce

Use a fresh disposable sibling studies tree with the mmsreside environment and a copy of its expanded audited runtime in this directory. With assertions enabled, run bash build.sh followed by bash test.sh. To regenerate the report from existing traces run python3 ../report.py from lab. All disk and emulator changes are confined to scratch copies.
