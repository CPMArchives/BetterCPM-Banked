# Q1.3.3.2.1 · Resume inside a running application

E is feasible for a single foreground caller and fixed printer binding.
Keep it conditional. The host experiment supports B and C under controlled
input pacing. An unbounded shared input stream can still block Skip.

## Evidence

| BASIC image | Fixed MMS code | Maximum COM before and after | Normal tests | Queue limit |
|---|---:|---:|---|---|
| cpmsim 63K | 512 bytes | 64,512 | [log](cpmsim-mms-trial.txt) | [log](cpmsim-mms-boundary.txt) |
| RomWBW 63K | 506 bytes | 64,512 | [log](romwbw-mms-trial.txt) | [log](romwbw-mms-boundary.txt) |
| cpmsim 62K | absent | 63,488 | [log](cpmsim-62-trial.txt) | [log](cpmsim-62-boundary.txt) |
| RomWBW 62K | absent | 63,488 | [log](romwbw-62-trial.txt) | [log](romwbw-62-boundary.txt) |

The harness compares the common region, bridge, system, RSX and MMS
metadata with the original driver study. It checks the padded 512-byte
slot in the 63K images and runs STAT MEM with MMS active. The low profiles
have no MMS. Bank 0 reuses test areas for the 91-byte control block,
55-byte input and resume module, 21-byte warm and queue helper, nine-byte
FIFO, 87-byte LIST block and 12-byte binding preflight. These are linked
sizes including padding. This replaces the earlier test menu and Abort
path. Coexistence with every earlier experiment remains unqualified.

## What ran

The driver is a loadable RSX with simulated SIO write and completion
results. Only the stage tree changes. All four normal boots exercise
these cases.

* The same unmodified DRI PIP 1.5 process sends a 16-character document
  to LST, encounters repeated refusal, takes Skip, copies a file and
  returns to its own star prompt. The operator resumes printing there.
  PIP requests a second job. The scripted printer is still busy for two
  retry intervals, then accepts Z exactly once. The harness checks the
  driver's total and last byte. It reads back the executable and copied
  record from the returned disk and compares both byte for byte.
* A separate one-shot PIP invocation encounters permanent refusal. The
  next transient verifies zero acceptances, only one submission and
  physical not-ready status. This checks removal of the logical discard
  state on a real CCP return.
* A diagnostic calls BDOS 5 and direct BIOS LIST. During suspension
  LSTST reports the discard route ready. Driver counters verify suppressed
  writes never reached it. The program reads literal Ctrl-] R and Ctrl-] S
  as keyboard data, then prints Z after either a private service call
  or an operator request. Its own readiness injection models repair.
* With delayed completion, F was already accepted before Skip. The
  diagnostic extends the old fixture to eight polls. The resumed write
  forces another completion check. The transcript shows F then Z and
  the provider records exactly two acceptances. A prior pending write
  must complete as a subroutine before the new byte is submitted. The
  first design could lose the new byte after a second check interval.
  The final code preserves it. Skip cannot retract accepted bytes.

## Scope of B and C

The operator uses a separate host endpoint. A curses window on an
80 by 24 operator PTY displays a suspended printer and returns Resume.
It restores all 1,920 cells including attributes and the cursor in its
own screen model. The background is a fixture containing the live PIP
copy command. The editor's display is never borrowed. This does not
verify a native TCAP overlay on an arbitrary legacy screen. The earlier
[study](../intervention/README.md) records the BASIC monitor limitation.

A host socket pair separates administrative input from application data.
One emulator serial stream then carries both. Ctrl-] doubles for literal
application data in the test adapter. Ctrl-] S requests Skip during a
failure. Ctrl-] R requests a retry or completion check while waiting,
and Resume while suspended. Printable commands in the script contain
no escape bytes. Resume and the private test request share the same
guest routine. This is a cooperating 7-bit link. It needs an agreed
codec, input pacing and reliable state synchronization. A raw terminal
could forge control bytes. The bell is a scripted test signal. The
adapter is not a general asynchronous protocol or a second physical UART.

## Failure boundary

During a failed write, the guest holds ordinary input for the caller.
With seven bytes forwarded and 64 held at the host until the guest
signals progress, Skip gets through and the BIOS reader verifies all
71 bytes in order. With eight bytes forwarded before Skip, the input
routine refuses to read another byte. LIST cannot return to the reader
that would drain the queue. Each negative run waits six seconds with
the emulator alive, then ends that disposable session. The host must
reserve control capacity through flow control or use an independent
transport. A larger FIFO only moves this boundary.

The burst probe uses BIOS output for its progress marker. A preliminary
BDOS string write could buffer a keystroke ahead of the direct BIOS
reader. Mixed BDOS and BIOS input ordering remains a separate risk.
The parser services requests at I/O calls. Control while a program is
computing or directly accessing ports is outside this trial. No task
switch, nested shell, intercepted warm return, arbitrary rebind, detached
terminal, hardware or job-aware spooler was tested.

## Reproduction

Prepare the four reference builds, input kit and DRIVER_LAB as in
[drivers](../drivers/README.md). Use disposable blank MD0 and private
disk copies. From a fresh study/resume directory run
`bash campaign.sh` with Python assertions enabled, curses and xterm
terminfo installed. Run `python3 verify.py` to check the eight saved
receipts alone. The full-queue timeout is an expected failure observation.
The disk hash precedes fixture insertion. Raw transcripts stay local.
