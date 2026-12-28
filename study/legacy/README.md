# Q1.3.3 · Legacy output recovery

Backward compatibility is required. Option E is conditional and requires
explicit opt-in. This study exercises the BASIC profile on disposable
emulator disks. It changes the build only in the staging tree. There is no
shipping command, ABI change or automatic assignment.

## Results

All four comparisons matched on the exercised application and file checks.
Two additional typeahead probes found unsafe opt-in behavior. No production
change was made. The normal series includes 20 boots, plus two 63K negative
tests. Controls were reused across the follow-up correction.

| Profile | Baseline | Trial | Maximum COM | Fixed MMS | Typeahead |
|---|---|---|---:|---:|---|
| cpmsim 63K | [Log](cpmsim-mms-stock.txt) | [Log](cpmsim-mms-trial.txt) | 64,512 | 512 | [Failed](cpmsim-ahead.txt) |
| RomWBW 63K | [Log](romwbw-mms-stock.txt) | [Log](romwbw-mms-trial.txt) | 64,512 | 506 | [Failed](romwbw-ahead.txt) |
| cpmsim 62K | [Log](cpmsim-62-stock.txt) | [Log](cpmsim-62-trial.txt) | 63,488 | absent | untested |
| RomWBW 62K | [Log](romwbw-62-stock.txt) | [Log](romwbw-62-trial.txt) | 63,488 | absent | untested |

## Controls

Each platform and memory layout gets five separate boots. The first two
are unmodified Banked controls, interactive and scripted. The next two
use the trial image. The fifth starts another application after an abort.
Unbound and explicitly bound tests run consecutively in the interactive
trial. The reference maps, disks and trial are built from the same source.
Compare within each platform to retain its terminal conventions.

* The harness copies five repository COM files into user 0 under distinct
  command names. It prints SHA-256 digests and reads the installed executables
  back from the returned media. It compares the bytes with the originals in
  third_party/dri-pip, dri-dump, dri-ddt and dri-ed. The programs are PIP 1.5,
  DUMP, ASM, DDT and ED. Test files and diagnostic COMs are separate.
* PIP prints two lines and copies a file. DUMP reads the record. ASM builds a
  small program. DDT displays memory and exits through G0. ED accepts keyboard
  input and saves a document. Compare application responses byte for byte
  with the same platform's control. Compare both PIP copies, ED documents,
  final HEX and PRN files and a SUBMIT copy on disk. The two trial assemblies
  use the same filenames, so only the final HEX and PRN survive.
* A separate SUBMIT and XSUB script feeds ED, prints through PIP and makes
  another copy. The trial has a delayed assigned printer. Compare the
  transcript, saved files and shipped SUBMIT and XSUB binaries to the control.
  This tests redirected input with recovery disabled.
* The legacy hook and echo probes are purpose-built, separate from the
  unmodified application tests. They exercise direct BIOS LIST, a public
  warm-boot interception, and Ctrl-P via cooked BDOS input. The probes do
  not establish the behavior of every intercepting shell.
* The emulator harness originally sent DDT commands in a burst. The RC2014
  baseline returned empty command prompts. Waiting for the console echo of
  each printable character allows a controlled comparison. Burst input
  remains outside the compatibility claim.

## Behavior and findings

The original unassigned LIST selector (IOBYTE 80h in the high pair) returned
without output. The first waiting prototype instead waited indefinitely
after a driver was loaded without binding. A cpmsim 62K probe timed out.
Preflight now checks for a route before entering the waiter. The same probe
calls BDOS 5 and direct BIOS LIST. The unassigned control and unbound trial
must both return without printing the probe bytes. This shortcut relies
on the experiment's single controller and removal protection. Production
code must distinguish a genuinely unassigned selector from a lost provider.

An explicit binding plus LIST selection still defaults to compatible waiting.
The driver refuses ten attempts, longer than the eight-attempt internal
budget. The waiter continues without prompting and PIP prints both lines.
In the private test interface mode 1 enables attended recovery. The short
prompts are test markers. R retries before acceptance. C checks an accepted
operation without reissuing it. A aborts. E stops only a confirmed optional
echo. The prompt goes directly to the platform transmitter. Input uses
the BIOS console. The test checks a single prompt between X and Y. No
production dialogue, display restoration or alternative console is claimed.

The pending-abort probe submits Q and intercepts the warm return. Unbinding
and removal must fail until completion. In a separate boot PIP issues Z
while Q remains pending. The first cpmsim 62K experiment returned Q alone.
The corrected path calls the pending-operation handler as a subroutine,
then submits the new request. The acceptance criterion is exactly QZ in
that order, with one check prompt. See legacy.mac and the last boot of
each trial receipt.

## Blocking finding on recovery input

The 63K typeahead probe waits for public BIOS CONST to report a queued
lowercase a before calling direct LIST. In the compatible delayed-output
case Q is printed and the caller reads its own a. With the device unavailable
and recovery explicitly enabled, the BIOS input routine reads that same a
as Abort. No answer is sent after the prompt. The intercepted warm return
proves the application was aborted. See the negative receipts. Reproducing
this defect is a successful experiment and a failed safety criterion.

Keep recovery opt-in and experimental. Do not use an application input
queue as authorization for a recovery decision. Flushing that queue would
also violate the compatibility requirement. A future design needs an
independent recovery channel or a proven mechanism for preserving input,
identifying fresh operator decisions and replaying queued bytes in order.
Unmodified applications can also own the entire display. Screen restoration
and input isolation need separate qualification before adoption.

## Placement and constraints

Relative to Q1.3.2 the wrapper occupies 92 bytes including padding, the
prompt routine 68 and assignment preflight 12. The 63K linear profile has
no ABORT symbol. Its extra 36 bytes restore the caller through a nine-byte
switch sequence copied to the existing exchange window at abort. The
other three profiles use the existing ABORT entry. No new common region
is reserved. These gaps may overlap other features in a full build.

This is a serialized synthetic SIO with observable output through the
console. The trial tests legacy LIST output only. It does not implement
reader recovery, hardware removal, physical serial timing, multi-task
ownership, protected typeahead, prompt isolation on full-screen displays,
or a safe unattended fault policy. In compatible mode a permanent failure
can keep the caller waiting. In attended mode a pending keystroke could
answer a prompt. The prompt abbreviations are unsuitable for release.

## Reproduction

In a fresh checkout prepare the input kit, DRIVER_LAB and the four reference
builds using the [original study](../drivers/README.md). Use blank virtual
MD0 media and disposable disks. From study/legacy run the following.

```sh
set -eu
bash build.sh
bash group.sh f
bash group.sh x batch
bash follow.sh
bash ahead.sh
python3 validate.py f
```

The controls use the original reference disks. The run harness also reads
the trial map to build identical fixture programs for both. The image
digest precedes insertion of test files. Output receipts keep complete
DUMP text and the final 240 or 280 characters of longer responses. Raw
sessions and working disks remain local. Use new work directories for
repeat runs.
