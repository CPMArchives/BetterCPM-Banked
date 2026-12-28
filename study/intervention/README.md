# Q1.3.3.1 · Who owns the recovery prompt?

Keep D conditional. The shared serial experiment passes ordinary typeahead
but fails the stronger requirement of deliberate operator action. Prefer
an independent operator path (C) when available. B can preserve a display
only where there is a way to restore it. It cannot identify a keystroke's
source. Keep recovery off by default. No release build or ABI changes.

## Isolated observations

| BASIC profile | Fixed MMS bytes | Maximum COM before and after | Intervention | Display probe |
|---|---:|---:|---|---|
| cpmsim 63K | 512 | 64,512 | [log](cpmsim-mms-trial.txt) | [log](cpmsim-mms-display.txt) |
| RomWBW 63K | 506 | 64,512 | [log](romwbw-mms-trial.txt) | [log](romwbw-mms-display.txt) |
| cpmsim 62K | absent | 63,488 | [log](cpmsim-62-trial.txt) | [log](cpmsim-62-display.txt) |
| RomWBW 62K | absent | 63,488 | [log](romwbw-62-trial.txt) | [log](romwbw-62-display.txt) |

All four behaved alike in the following tests. COMPLETE includes the
expected negative controls. The RSX uses simulated SIO outcomes and a
synthetic timeout. No electrical timing or physical peripheral was tested.

* With recovery off, a delayed LIST completed without a bell and a waiting
  lowercase a reached the application. With recovery on, the guest drained
  pending input, emitted BEL, waited for Ctrl-] and only then offered a
  choice. After three retries the same a reached BDOS input. After eight
  saved characters the prototype silently retried and returned abcdefgh
  in order. On a permanent refusal a full queue can block intervention
  indefinitely. No assurance extends to bytes lost upstream.
* Unmodified DRI PIP 1.5 printed Z once after three retries on refusal,
  and once after a completion check on an already accepted write.
  A driver counter checked one acceptance each time. An invalid response
  repeated the menu. Explicit Abort reached the caller's warm-boot hook.
* The shared-line negative test injected Ctrl-] and lowercase a 150 ms
  apart after BEL, without waiting for a menu. This simulated paced paste
  triggered EARLY ABORT in all four runs. A longer gesture remains data
  that an application can send. BEL itself is ambiguous.
* The separate-source harness queued those same bytes on an application
  socket, accepted an explicit request and Continue on a different
  operator socket, and delivered both bytes intact to BIOS input after
  completion. This demonstrates host arbitration in a scripted exchange.
  The emulator still has one guest stream. No second UART, asynchronous
  takeover or robust framing for arbitrary traffic was demonstrated.
* On each BASIC disk MONITOR ANSI rejected the switch and the repository
  REGTEST failed. This rules out relying on B here. The cooperative SDK
  initializes its own 1,920 cells. Restoring an unrelated legacy screen
  requires independent display state. Native overlay recovery remains open.

## Memory and failure history

The staged build reuses the legacy test control area, relinquishing some
diagnostic operations. The menu occupies 70 bytes. Replay and Abort
cleanup occupy 34 bytes at 4ED4h, immediately followed by a nine-byte
queue at 4EF6h. They consume the remaining 43 bytes of this Bank 0 gap.
The two BIOS call substitutions preserve instruction sizes. The harness
compares common, bridge, system, RSX and MMS metadata to reference builds
and checks the fixed kernel in both 63K images.

An early queue at 12E2h collided with the warm-return routine installed
at 12D8h by src/banked/mms/rc/install.mac. RomWBW exited after MMSINIT.
The final layout avoids this runtime allocation. An early Abort also
replayed a saved a into the next command on cpmsim. The final Abort
clears only this private queue, sacrificing its typeahead. It cannot
dispose of unrelated upstream buffers. The following NORMAL command
and maximum COM succeeded on all four corrected images.

## Reproduction

Prepare DRIVER_LAB, the input kit and four baseline disks per
[driver study](../drivers/README.md). Use disposable media with blank MD0.
Run in a fresh study/intervention directory with assertions enabled.

```sh
set -eu
bash build.sh
for p in cpmsim romwbw; do
  for k in mms 62; do
    for mode in trial display; do
      python3 -Bu run.py "$p" "$k" "$mode" > "$p-$k-$mode.txt"
    done
  done
done
```

The displayed disk hash precedes fixture insertion. Logs retain the tail
of each response. The display boot omits the unused legacy RTC fixture
named TCAP and runs the repository region probe separately. The prior
[application comparison](../legacy/README.md) used different BIOS code.
Only PIP and focused diagnostic programs were exercised in this trial.
