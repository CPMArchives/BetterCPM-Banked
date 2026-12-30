# Q1.3.2 · Readiness and timeout feasibility

This BASIC emulator study extends [Q1.3.1](../removal/README.md) in disposable
images. The Bank 0 waiter runs between bounded Bank 2 RSX calls. The test
driver models one serial endpoint. Clock progression, hardware responses
and cancellation are injected. The study requires no live RTC or CTC.

| Profile and receipt | Largest COM | Fixed MMS | Free MMS before and after | 128 single polls, ms | 128 eight-poll calls, ms | Extra poll, µs |
|---|---:|---:|---:|---:|---:|---:|
| [cpmsim 63K](cpmsim-mms.txt) | 64,512 | 512 | 122,240 | 0.469 | 1.905 | 1.57 |
| [cpmsim 62K](cpmsim-62.txt) | 63,488 | absent | — | 0.510 | 2.057 | 1.70 |
| [RomWBW 63K](romwbw-mms.txt) | 64,512 | 506 | 244,992 | 15.045 | 72.489 | 64.07 |
| [RomWBW 62K](romwbw-62.txt) | 63,488 | absent | — | 13.425 | 67.819 | 61.24 |

Each run boots independently. The maximum-size COM runs before installation
and after unload. The common, bridge, system, fixed MMS and RSX layout checks
use the original reference maps. Fallback images omit MMS.

## Test cases

The original integration builder reported selector 80h unavailable because
that selector had no target. The Q1.2 experiment added LIST routing without
updating LSTST. This experiment connects the same provider to the public
BIOS status vector and leaves the other selectors alone.

| Command | Required observation |
|---|---|
| READY, OFFLINE | CRT ready, unbound experimental selector unavailable |
| NORMAL, WRITE, CHECKIO | Two status calls cause zero writes. BDOS 5 and direct BIOS LIST accept one byte each |
| BINARY | Compare each accepted byte with 00h, 09h, 0Eh, 15h, 80h and FFh, then verify all six echoed bytes |
| BUSY | NOWAIT returns after one attempt. Timed wait expires after three ticks across FEh to 01h. Missing and frozen clocks each exhaust eight attempts. Simulated cancellation ends WAIT on attempt four. Zero acceptances |
| RETRY | Status ready followed by two busy responses. Third attempt accepted once |
| GONE | Permanent absence returns after one step |
| LATE | Accepted output times out during completion. LSTST reports busy. A second request makes no new submission. CLEAR and UNLOAD are refused |
| FINISH | Two more completion checks finish the original byte. Another completion request fails |
| UNKNOWN | Indeterminate completion, attempted resubmission, successful reconciliation. Only one byte accepted |
| ASYNC | Explicit NOWAIT submission and separate completion polling. One acceptance |

The COM probes check values inside the guest. A failing assertion prints its
letter and observed value. The host also checks the echoed output. The trial
uses separate data and control operations after an early design used byte
values as commands. The synthetic driver records the byte and counts attempts
and acceptances. Bank 0 echoes it on completion for observation.

## Cost and limits

The linked increase over Q1.3.1 is 272 bytes including instrumentation.
Bank 0 adds 128 bytes for the wait loop, 22 for the poll and cancellation
checks, 91 for experiment controls and state, 16 for BIOS changes and five
for the character gateway. Bank 2 adds five bytes each to policy and printer
dispatch. The waiter originally exceeded its 128-byte slot. Splitting the
limit checks into the gap after the resolver made it fit exactly. The
private control block uses 91 of 92 bytes. These addresses can conflict
with other profiles including ECP and full TCAP. Integrated placement is open.

BENCH alternates 128 NOWAIT calls with 128 eight-attempt busy calls three
times. Each attempt includes a Bank 2 round trip. Host monotonic time between
terminal markers includes scheduling, transport, lookup, driver and loop
costs. The table reports median batches and the median paired difference
divided by 896 extra attempts. These are accelerated emulator observations.
They cannot determine a physical poll duration or isolate the bank switch
alone. Prefer immediate status and bounded retries with yielding for longer
waits. An attempt budget can expire before a slow valid clock advances.

The trial protects one pending transaction by blocking route changes and
retaining the standing binding. It does not implement concurrent handles,
an independent hardware time source, scheduler yielding, a real cancel key,
or recovery from a nonreturning driver. The injected clock advances one
tick per sample in timed mode. Its 8-bit arithmetic tests rollover only.
The numeric limits are test fixtures. Real deadlines must span the whole
request even across repeated polls. Legacy output failure recovery is still
open. A program looping on LSTST controls its own wait.

## Reproduction

Prepare the [driver study](../drivers/README.md) inputs and reference maps,
use an empty virtual MD0, and start in a fresh study/readiness directory.
Run the following with Python assertions enabled.

```sh
set -eu
bash build.sh
bash test.sh binary
python3 validate.py
```

Receipts include the image hash before inserting fixture files and the last
280 characters of long command responses. Repeated timings will vary.
