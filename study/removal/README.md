# Q1.3.1 · Protecting a driver during removal

This isolated experiment adds a Bank 2 check to the [binding trial](../binding/README.md).
It tests the RSX manager on the BASIC emulator profiles. All driver packages
are synthetic. The commands, status bytes and addresses are private to the
experiment. Production sources and disk distributions are unchanged.

## How the check works

The study redirects both existing calls to IDLE to a wrapper. It starts
with IDLE, including the reference count, callback, deferred transfer and
pinned-service checks. Ordinary services continue through the usual path.
For a marked driver the wrapper checks the clock selection or the printer
route, then any applicable SIO or CTC flags. The existing dependency graph
check still runs before removal commits. All commands are serialized.

* **RTC.** A unique AUTO selection or an explicit selection protects the
  matching clock. A preference for an absent unit leaves an unrelated
  provider removable. OFF releases the assignment.
* **SIO.** A nonzero PRINTER entry represents a standing assignment.
  Resolve the current alias and channel mask at removal time. Protect the
  whole provider, including between writes and during IOBYTE overrides.
  A failed lookup with a standing request conservatively blocks the one
  possible controller. SCREEN changes output. CLEAR releases the standing
  assignment. An alias by itself does not keep the provider loaded.
* **CTC and SIO busy state.** One byte per nonreusable ordinal represents
  output pending, timer armed and interrupt attached. The fixture writes
  those flags for a sole live test controller. It does not operate hardware.
  A real driver needs a reliable way to declare and drain these conditions.
* **Ownership.** BDOS F0h subfunctions 3 through 8 exercise actual RSX
  hold, release, queue, delivery, deferred copy and completion operations.
  Two holds survive a single release. A third release is refused. These
  are counts, with no task identities or automatic cleanup in this trial.

The same check is linked into replacement. The Q1.1 experimental driver
registration path already restricts admission to a single load. These
runs test UNLOAD, without claiming driver replacement support.

## Counterexample and correction

In the [first cpmsim 62K design](negative.txt), a timer flag occupied
offset 1 of the private 128-byte driver state. Completing an RSX deferred
copy replaces all 128 bytes, including the timer flag. The final command
incorrectly returned RSX updated while the timer was armed. That transcript
ends at the unexpected success and is excluded from passing counts.

The revised table at 26F1h–26F7h is indexed by the existing ordinal
and lies outside the transfer destination. In each main run, locate ARMED,
SUBMITIO and FINISHIO. The following unload must still be refused. IDLEDEV
then clears the flag and permits removal. The channel mask in the earlier
binding trial still lives in the transfer area. The transfer tests use a
CTC payload preserving its mask. A production layout must separately
protect registration metadata before exposing arbitrary transfers.

## Memory

| Change relative to Q1.2 | Bank 2 bytes |
|---|---:|
| Check before removal | 79 |
| Ordinal lookup helper | 11 |
| Seven busy flags | 7 |
| **Removal logic and storage** | **97** |
| Test flag writer and command dispatch | 47 |
| **Whole experiment** | **144** |

The guard and writer use 121 of 124 bytes at 2484h. The helper extends
the alias component to 154 of 160 bytes. The policy component uses 152 of
160 bytes including flags and test dispatch. The 2,044-byte leaf engine
keeps its size. The trial leaves little room in these particular gaps.
It sets no production size guarantee for owner tables or device shutdown.

## Tests

The main test covers direct and named routes, readmission, clock selection,
simulated busy states and overlapping dependencies. The isolated test
removes and reloads a provider between individual RSX operations to prove
each release works independently. The graph test first refuses a client
with a missing import. After loading the SIO, the client alone blocks
removal. Removing the client still leaves an assigned printer protected.
Each run also checks TCAP name rejection, maximum-size COM execution and
memory reporting. Receipts include the linked image digest before adding
test files and up to the last 280 characters per command response.

| Profile | Main | Isolated | Graph | Maximum COM | Resident MMS | Free MMS bytes |
|---|---|---|---|---:|---:|---:|
| cpmsim 63K | [Log](cpmsim-mms-main.txt) | [Log](cpmsim-mms-isolated.txt) | [Log](cpmsim-mms-graph.txt) | 64,512 | 512 | 122,240 |
| RomWBW 63K | [Log](romwbw-mms-main.txt) | [Log](romwbw-mms-isolated.txt) | [Log](romwbw-mms-graph.txt) | 64,512 | 506 | 244,992 |
| cpmsim 62K | [Log](cpmsim-62-main.txt) | [Log](cpmsim-62-isolated.txt) | [Log](cpmsim-62-graph.txt) | 63,488 | absent | n/a |
| RomWBW 62K | [Log](romwbw-62-main.txt) | [Log](romwbw-62-isolated.txt) | [Log](romwbw-62-graph.txt) | 63,488 | absent | n/a |

All 12 runs passed with 24 expected refusals, 16 successful unloads and seven
maximum-size COM executions per profile. The counts include ordinary
dependent RSXs. The common region, bridge, fixed MMS component where
present, system records and RSX layout must match the unmodified controls.
The two fallback images boot separately.

## Limits and recommendations

AUTO can become ambiguous when a second RTC appears. In the isolated test
an existing hold keeps the first provider installed while CLOCK returns 3.
In the graph test an explicit selection remains stable across admission.
Returning to AUTO with two candidates releases the explicit selection.
The remaining clock becomes protected once unique. Keep a specific provider
reference for active users and apply automatic discovery to new requests.
The current hold alone cannot make a fresh lookup return that provider.

The trial does not implement suspended task accounting, abnormal termination
cleanup, asynchronous interrupt exclusion, real DMA, active physical timers,
serial drains, error diagnostics or recovery after unexpected hardware loss.
The generic refusal is sufficient for this test. Configuration persistence,
forced removal and recovery policy are outside this study.

## Reproduce

Prepare the input kit, four reference maps and disposable emulator environment
as in the [driver study](../drivers/README.md). Start in study/removal with
a fresh runs directory. Run `bash campaign.sh`. It stages fresh 63K trees,
builds both fallback images, runs the three cases per profile and validates
the receipts. Use an empty virtual MD0 on RomWBW. The negative transcript
is historical evidence from the discarded design.
