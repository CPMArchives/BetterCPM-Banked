# BetterCP/M Banked · Console buffering and interrupt integration

25 December 2026 · BIOS and character-device development thread · Banked 1.1 studies on cpmsim and RC2014 RomWBW RCZ80_std 3.6.0

## Assignment for the receiving thread

Determine how BetterCP/M can preserve typeahead and service time-sensitive devices during long banked operations. Compare reuse of native firmware buffering with a BIOS-managed receive queue. Start by tracing the first character through the normal firmware path and the failed forwarding experiment. Establish who owns the vector, stack, mappings and unread bytes at each transition. Use the same conditions to compare the two solutions. Report any changes required in the bank switcher or callers to the MMS thread.

The owner approved **Option D for per-owner accounting**. MMS performs one serialized, interruptible traversal on request. It must preserve a stable view, reject unsafe reentry and keep critical sections short. It may allocate memory for other subsystems. The BIOS and character-device layer own console reception, buffering and delivery. A reporting utility requests and formats results. Keeping input alive cannot depend on that utility remaining loaded.

The division of responsibilities is settled. Queue size, addresses, firmware reuse, interrupt mode, driver design, flow control and overflow policy are open. The experimental queue and vector are test fixtures. No production change was authorized by the handoff. Preserve the fixed 512-byte MMS ceiling, target 63 KiB TPA (0100h–FCFFh) and use the unchanged ROM for comparison. Account for any additional banked storage and transient workspace separately.

## Starting evidence

The following isolated studies are in [the tested repository revision](https://github.com/CPMArchives/BetterCPM-Banked/tree/cfe99b281ec056ac594e7409123e52bb77e18b28/tools/studies). Each README includes reproduction instructions. Use disposable media and the expanded emulator profiles. XSUB was displaced. These results do not qualify physical hardware.

1. [Owner accounting](../../tools/studies/mmsowners/README.md) found that ownership could change between batches without changing global totals. A stable traversal avoids stale attribution.
2. [Interrupts disabled](../../tools/studies/mmspause/README.md) measured a roughly 750 ms cpmsim and 668 ms RC report at 4,590 objects using 7.372 MHz for conversion. cpmsim retained the terminal burst. The RC ACIA overran and retained only the last of 16 bytes. Pending timer requests coalesced.
3. [Interruptible traversal](../../tools/studies/mmsirq/README.md) used a transient IM 2 handler in always-visible RAM. All 1,978 nested probes through the guarded entry were refused. Other entry paths could bypass the guard. cpmsim temporarily redirects SP during its fast copy. Masking that short transfer allowed the trial to complete. RC uses LDIR on a normal stack. NMI safety remains unverified.
4. [Console coexistence](../../tools/studies/mmscoexist/README.md) and [checked results](../../tools/studies/mmscoexist/results.txt) tested 32 scans on each platform. The normal reader used BDOS functions 11 and 6. In a separate trial the host sent BIG followed by carriage return during the scan. After warm return the CCP ran BIG without retyping, twice per platform. This catches failures that immediate readback misses.

| Observation in the coexistence study | cpmsim | RomWBW |
|---|---|---|
| Receive path | Existing host PTY | Temporary ACIA handler and banked handoff |
| 16 and 128 bytes | All in order | All in order |
| 129 bytes | All returned | First 128 retained, last discarded in each of four overloads |
| Synthetic 100 Hz requests acknowledged during scans | 1,104 of 1,104 | 986 of 986 |
| Fixed MMS bytes including platform scratch | 512 | 499 |
| BIG loads verifying 64,512 bytes | 18 | 18 |

cpmsim still used the trial interrupt setup. The host terminal retained input without a new guest receive queue. The RC console and serial tests used the same ACIA0. Neither system exercised a second live UART. The finite bursts began about 5.5 ms into the interval at a nominal 115,200 baud, 8N1. A 128-byte queue holds only about 11.1 ms at that sustained rate. Timer acknowledgments do not demonstrate a functioning production clock or preservation of another ISR.

## RomWBW findings to reproduce

Read [boot.mac](../../src/banked/romwbw/boot.mac) and [io.mac](../../src/banked/romwbw/io.mac), especially VECTOR, FW, RX and STATUS. Bank 0 uses 0038h for code. FW temporarily exposes the saved IM 1 vector on a private stack around firmware calls. Copying four saved bytes from 7810h to the test IM 2 target stalled on the first key even in the waiting control. The trace reached 0038h. The cause is unresolved. Do not infer a defect in the normal firmware handler.

The fallback received into transient high RAM, then published at most 128 bytes to storage page 60, 0500h–057Fh. A 42-byte adapter at 7AD0h–7AF9h redirected the BIOS read and status jumps until the last byte, then restored the targets. This used 170 additional banked bytes outside the MMS slot. The bytes remain in RAM after draining. The original placement at 7AC5h passed immediate reads but only B reached the shell. Starting at 7AD8h disrupted COLD and BIG. The final range passed the sampled 63K paths. It overlaps the 62K remapper reservation in [build_banked_slices.py](../../tools/build_banked_slices.py). Audit both ranges across boot, disk I/O, warm return and recovery before proposing any permanent placement.

## Decisions and qualification requested

- Compare native receive buffering, an OS queue and flow control. Identify the simplest arrangement that covers ordinary typeahead. State separately what sustained serial transfer would require. Retain a polling path where appropriate.
- Define ownership of pre-existing input, arrivals during handoff, repeated reports, aborted calls, warm return and cold reset. Specify ordering, overflow notification, backpressure and behavior with no reader. Avoid silently overwriting pending input.
- Verify vector and register restoration, alternate registers, stack bounds, page mappings, interrupt enable state and safe chaining. Check every MMS entry for reentry and ensure handlers can run without calling a busy allocator. Include ordinary BDOS, direct BIOS and firmware paths.
- Test status without consumption, blocking reads, parity and case, control keys, redirected devices, concurrent output, timer jitter, bursts crossing entry and exit, continuous streams and another installed handler. Recheck BIG after warm return and COLD. Measure worst observed mask intervals and report all gaps in coverage.
- Return a memory map and cost comparison, traces, failure cases and a proposed BIOS–MMS contract. Keep prototype addresses provisional. Read the latest AGENTS.md and recording guide, consult EDR-0112, EDR-0167, EDR-0785 and EDR-0861, and submit candidate records for new decisions.

[Approved scope](decisions/pending/2026-12-25-mms-q9-console-boundary.md) · [MMS requirements](../../specifications/MMS-Q6-ACCESS.md)
