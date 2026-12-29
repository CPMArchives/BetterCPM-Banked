# LIST input ownership investigation

Historical trial. The [next correction](../prefix/HANDOFF.md) replaces single-letter raw replies.

The baseline is PR #98 at 3e6a1a5f. The Git tree was f9e5408f6d36361840089c1d370ab1fc776c171d. GitHub main resolved independently to f4a66c59. The merge base was e18bb190 and the private prospective merge tree was f3cac102abc5d85036068c29308ad97c98a7cf46. The original direct build matched the staged system, provider disks and manifests on all four profiles. No trial merge was published.

## Baseline tests

Apply the diagnostic diffs to disposable copies of the pinned sources only. They reproduce failures and must never be counted as positive qualification. Run from the staged study directory with the same fixtures as recovery.sh. Copy the integrated includes into coexistence, with the coexistence versions taking precedence. Set runs/protected to the driver build root.

- Apply gate.diff to rc2014.c after panel.py and fault.py. Recompile rc2014.o, acia.o and z80sio.o and relink. Generate ordered.py from device-io/product.py with ordered.diff. Run python3 -Bu device-io/ordered.py romwbw 62 burst alone order1, then substitute ctc for alone. Repeat for mms. The CPU pauses in the first blocked status read. The host places R, S and Ctrl-C on the wire before allowing the guest to ask a question. No operator response follows either question. The guest consumes the queued R and S. A second injected status retains TX ready while removing the SIO identity. After restoring the status, explicit Retry must deliver exactly one Z.
- Generate saturation.py from coexistence/run.py using saturation.diff. Run python3 -Bu coexistence/saturation.py cpmsim 62 pending cap1 and repeat with mms and with romwbw. In PIP, type copy.txt without a recovery key. Observe the automatic Skip and the eight saved letters. The ninth key is the equals sign. Complete the copy and compare the resulting file. The owner subsequently accepted this automatic Skip even though intended output can be lost.
- Generate adapter.py from the original run.py using adapter.diff. Save study/coexistence/credit.py from 2768b4b7 as prior.py alongside it. Run python3 -Bu coexistence/adapter.py cpmsim 62 recovery old1 and repeat with mms. The earlier parser rejects decimal 46 following 1Eh on the first receipt. The host-side assertion ends the test. There is no handshake for an old adapter. Upgrade the adapter before enabling managed mode. Keep ordinary raw terminals unframed.

## Revised behavior

Before each raw question, move bytes already readable on the console to the application FIFO. Never dequeue a ninth key when the FIFO is full. At eight keys the guest announces LIST skipped, suppresses output and leaves the keys for the caller. After a question the operator can still press R or S in either case. Unreadable bytes in transit can arrive after the check. Raw single-key control cannot determine their intent. The managed adapter separates control frames from quoted application input.

QUEUE_PROBE=1 on a pending run adds a permanent busy test, an eight-key PIP copy and an EARLY.COM test. ADMISSION_PROBE=1 on a core run checks seven admissions, rejection of the eighth and continued use of the seventh provider. EARLY.COM waits for BIOS CONST to report a queued S before invoking BDOS function 5. Only a later lowercase r then s may resolve the two questions. The application must read back the original uppercase S. The normal pending run still checks delayed completion and permanent ownership.

The revised serial test checks the same pre-question burst. It expects RS at the next interactive PIP prompt after an explicit Retry delivers one Z. The overrun control records the lost third byte and the status reset. The separate wrong-status test challenges the provider after a successful bind. BURST_CTC=1 exercises CTCH with B bound before and after the stall.

The old recovery directory records the earlier implementation. Its burst result is a negative control for typeahead intent. Independent requalification remains required.

## Why a single check failed

A blocking read in the 62K guest returned 52h after the nonblocking check had returned zero. Moving the check into the prompt still let R request a retry. See diagnosis/prefix-62.txt. The four hex columns are PC, A, HL and the byte count at 05DAh before each sampled instruction. At 4EF8h A is the completed status. At 5873h it is the raw intervention key. At 5F39h it is an application key. A gate at the first stalled poll orders terminal input before the question, but cannot force HBIOS to report those bytes immediately.

With 32 passes through the drain, 63K returned RS to PIP and 62K returned only S. See diagnosis/poll32-62.txt and the short PIP excerpts. The selected loop uses DJNZ with B initially zero for 256 passes. It checks the count before every read. It uses 4BC4h in the menu and the existing question slot plus 4EF3h–4EFCh and 5F34h–5F3Eh. The linked replay code ends at 4EF2h and the monitor window starts at 4EFDh. This is a bounded latency trade-off. Input arriving after the final check can still be interpreted as an operator key. The full FIFO never waits for a ninth byte. Use managed framing when application input must be distinguished from controls.

## CTC trace

Run `python3 -B study/device-io/intervention/ctc/check.py` to check the saved samples. Each row contains the CTCH offset, guest PC, I, interrupt mode, IFF1, SP, A and HL in hex before instruction execution. The offsets are tied to this build. Entry and return use IM1, I=0, interrupts disabled and SP=73FCh. The trace includes IM2 interrupt returns and the channel 3 reset. It samples the private stack at these points and does not establish its worst-case depth.

To reproduce in disposable copies, apply ctc/instrument.diff to the diagnostic rc2014.c after applying the current fault hooks. Force compilation and relink, then set CTCSIM to that executable. In study/device-io apply ctc/state.diff to product.py with output state.py. Run `python3 -Bu state.py romwbw 62 irq dyn`, repeating with noirq and with mms. Save each log and ctc-state as in the ctc directory. The ACIA control injects v at the sixth timer request, waits for the 78h handler to return FFh, completes VER /V at the prompt and repeats five successful requests. The omitted-controller runs expect zero. Each run ends with a failed lookup following unload.

Channel 3 and the shared CTC vector must be free before invoking CTCH. The pinned emulator profile dedicates them to the fixture. The guest has no general arbitration with arbitrary firmware. Keep the SIO and ACIA media separate. These results apply to the opt-in BASIC images only.
