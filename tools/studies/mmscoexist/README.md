# Option D and the existing BetterCP/M console

The [interruptible owner study](../mmsirq/README.md) consumed its own input. This study tests whether input survives for normal consumers. The answer is conditional. cpmsim kept the existing PTY input path. RCZ80 needed a temporary receive handler and a banked handoff to the existing BIOS. Direct firmware forwarding failed. Neither build proves coexistence with arbitrary installed interrupt handlers.

## Measurements

Each profile ran four configurations with two boots each, two occupancy levels (1,024 and 4,590) and a single byte and a burst per level. Totals below exclude the two controls per boot.

| Result across 32 scans per platform | cpmsim | RomWBW RCZ80_std 3.6.0 |
|---|---:|---:|
| Injected bytes | 1,124 | 1,124 |
| Verified in order via BDOS 11 and 6 | 1,116 | 1,112 |
| Bytes left for the CCP, two BIG commands including CR | 8 | 8 |
| Dropped bytes in four deliberate 129-byte bursts | 0 | 4 |
| Scheduled timer requests acknowledged before report end | 1,104/1,104 | 986/986 |
| BIG loads through FCFFh | 18 | 18 |
| Fixed slot including platform scratch | 512 B | 499 B |
| TPA | 64,512 B | 64,512 B |

The 16 and 128 byte bursts were delivered completely. The 129th byte on RC was discarded once per deliberate overload with a diagnostic marker. No ACIA overrun was observed in these final trials. The marker is test instrumentation only. A production overflow policy remains open. The CCP test injects BIG followed by carriage return during the final large report, skips the test reader, verifies accounting and returns through the normal warm path. The host waits for the extra BIG success without typing the command. The run then continues through COLD and repeats. Normal console output, command editing and subsequent disk activity worked in these paths.

[Results](results.txt) show marker duration in T-states, including the report and guards, excluding subsequent publication and reading. Use 7,372 T per ms for comparison only. Controls 180/181 wait with interrupts enabled. Pairs 182/183 and 184/185 are measured scans in ascending occupancy. Even markers send one byte. In exit runs 185 has zero BDOS bytes by design. The test checks queue contents after return, not live display latency. Input begins near 40,640 T and is scheduled at 640 T intervals, nominally 115,200 baud 8N1. This finite burst does not cover a sustained stream across a whole scan or the exit boundary.

## Test implementation

The parent gate serializes entry by cooperating callers. Both clients set up a temporary high IM 2 table, restore I and select IM 1 under DI before calling the OS. These exact entry and return assumptions are private to the experiment. No pre-existing user interrupt chain was installed. The injected 100 Hz timer uses the earlier emulator interrupt path, independent of host time. The short trials have no injected timer. Neither timer handling nor elapsed time establishes production clock accuracy.

On cpmsim the handler only acknowledges the test timer. No receive code consumes the terminal during a report. The original BDOS status and direct console input functions read the host queue afterward. The short mask around the SP copy remains in place. No second live UART was present in this profile.

On RC the console and serial input share ACIA0. In src/banked/romwbw/io.mac FW exposes the saved firmware vector around a call on the private stack. Simply copying its four bytes from 7810h into the temporary IM 2 target stalled on first input even in the waiting control. The watchdog ended that experiment. A diagnostic trace reached 0038h and did not resume the interrupted control. The exact cause remains unresolved. This is no evidence of a defect in the normal firmware path.

The working RC trial intercepts the ACIA during the scan, using the earlier transient guarded entry and high handler. It bounds the receive queue at 128 bytes. Under DI it publishes queued bytes to storage page 60 at 0500h–057Fh and a 42-byte reader at 7AD0h–7AF9h on the system side. It checks the original read and status jump targets, redirects them to return queued characters and restores both targets on consumption of the last byte. Firmware output is unchanged. The original 0038h vector is never patched by the reporting client. The test compares the switcher window before BDOS readback and refreshes its reference after legitimate OS calls. The existing owner fixtures and repeated cycle checks still pass.

This costs **170 bytes of banked space outside the 512-byte core slot** plus transient TPA workspace. Banked services and overlay remain 2,998 bytes per platform, with the separate cpmsim transfer helper. The RC reader and queue contents remain in RAM after draining. The two regions require demonstrated ownership before integration. An initial 7AC5h placement passed immediate reads but the shell received only B. An instruction trace showed changed execution in the hook on warm return. A 7AD8h placement interfered with COLD and BIG execution. The final placement passed the tested paths only. The 62K sector remapper uses part of this range. Never install these probes on production media.

## Open work

The test deliberately starts with empty input queues. Resolve ordering with already pending firmware bytes, input arriving during handoff, back-to-back reports, queue overflow, abort recovery and hardware flow control. Publishing over a pending queue is unsafe. The diagnostic checks are not a rollback protocol. Give the OS ownership of any production queue and its interrupt entry. Verify actual live ranges and warm and cold behavior before assigning addresses. No continuous serial transfer, independent AUX channel, transmit timing, arbitrary ISR chaining, NMI, real board or unmodified production integration has been qualified. No ROM changes were made.

## Reproduction

Start in a clean disposable tools/studies tree with the parent study prerequisites, LAB, REPO, KIT, assembler and Python paths. Use assertions. The scripts rebuild instrumented emulators and the tested client sources and use the original ROM hash check. These are expanded memory profiles. The optional direct forwarding control is expected to stop at the watchdog and should be run separately.

~~~sh
set -e
unset TICKS BURST
bash mmscoexist/make.sh
bash mmscoexist/test.sh cp single a
bash mmscoexist/test.sh rc single short3
export TICKS=1
BURST=128 bash mmscoexist/test.sh cp single tick
BURST=128 bash mmscoexist/test.sh rc single long3
BURST=129 bash mmscoexist/test.sh cp single limit
BURST=129 bash mmscoexist/test.sh rc single limit3
BURST=4 bash mmscoexist/test.sh cp single exit
BURST=4 bash mmscoexist/test.sh rc single exit3
python3 mmscoexist/check.py
~~~

Optional failing control with no timer injection is run with `env -u TICKS BURST=16 bash mmscoexist/test.sh rc single direct`. The intermediate placement trials and extra PC tracing are described above and excluded from the final measurements.
