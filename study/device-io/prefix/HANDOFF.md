# PR #98 · EA-98-01 LIST recovery

29 December 2026 · Developer retest for independent Engineering Assurance

**Keep the merge and publication hold.** Review the revision containing this report. Its parent was [81eb67ea7550a70238f65e149ea04867d0c61432](https://github.com/CPMArchives/BetterCPM-Banked/commit/81eb67ea7550a70238f65e149ea04867d0c61432). The [build hashes](build.sha256) identify the four system disks, six provider disks and four manifests. The staged maintenance build using 6aebccdbff82759a68ac6fe455a910ff11349d4c and a second build using the previous integration trial tree f3cac102abc5d85036068c29308ad97c98a7cf46 with these driver sources and builders matched byte for byte. This comparison does not qualify a future merge with a moving main branch.

## Defect and intervention

The old raw terminal treated a single S as permission to discard output and R as permission to try again. A finite poll loop before printing the question could not protect data still in transit. In both RomWBW ACIA profiles a BIOS client waited for X, requested LIST and printed @ on return. The emulator paused before transmitting L. The host supplied S or R and released the pause. The ACIA recorded TX 4C, RX 53 or 52, TX 49. Only one key had been saved. [S returned immediately](before/62-wire-before.log) and [R caused a second question](before/mms-earlyR-before.log). Both lost the letter. Neither case qualified for automatic Skip.

The new raw prompt requires **Ctrl-] then R** for Retry or **Ctrl-] then S** for Skip, in either case, on every question. Wait for the question before replying. Readable input is preserved first. While waiting, the raw reader saves bare letters and Ctrl-C as data. A lone prefix waits for its suffix. Double it for a literal 1Dh. Other non-command suffixes save the suffix only. Ordinary BIOS input outside intervention and managed receipts and credits retain their prior behavior.

The reader checks the eight-key limit before reading. At capacity it announces LIST skipped, suppresses further output and returns without taking a ninth key. This is the owner's explicit exception and can lose intended output. Skip cannot recall an already accepted byte. An unquoted prefix and command in pasted data during intervention can still request an action. The terminal must pass Ctrl-] through. A disconnected console cannot supply a reply. No timeout or new cancellation command was added.

## Targeted results

| Emulator | TPA | Raw cases | During first two prompt letters | Stalled SIO B |
|---|---|---:|---|---|
| cpmsim | 62K | [7](timing/cpmsim-62-boundary.txt) | No ACIA gate | Not applicable |
| cpmsim | 63K | [7](timing/cpmsim-mms-boundary.txt) | No ACIA gate | Not applicable |
| RomWBW | 62K | [9](timing/romwbw-62-boundary.txt) | XS and XR returned intact | [Aa then AaZ](timing/62-cancel.txt) |
| RomWBW | 63K | [9](timing/romwbw-mms-boundary.txt) | XS and XR returned intact | [Aa then AaZ](timing/mms-cancel.txt) |

Each non-full BIOS case waited through three deliberate failed retries before explicit Skip. The guest checked four attempts, zero accepted bytes and the returned keys. Tests covered both cases of R and S, Ctrl-C, seven keys, literal prefix and a non-command suffix. In the full case XABCDEFG filled the queue. H remained available and the guest returned XABCDEFGH in order. The exercised raw input and question routines remain within 31 and 64 bytes respectively.

The separate SIO B test used DRI PIP. After three failed retries with the stall still active, deliberate Skip left the channel at Aa. A new request failed three more retries. Removing the stall and retrying added exactly one Z. VER /V ran after each return. This is a byte capture on an emulator. The BIOS tests use a provider fixture. Neither establishes physical printer behavior.

## Reproduction

Use the kit, lab and clean staged build in [RECOVERY.md](../RECOVERY.md) through recovery.sh. Use the new commands displayed above. Here mms denotes 63K and 62 denotes the fallback. From the repository root run the following for the supplemental suite.

```bash
export DRIVER_TIMING_SIM="$SCRATCH/timing"
bash tools/rc2014/build-usb.sh "$EMULATORKIT" "$DRIVER_TIMING_SIM" --driver-timing
bash study/device-io/timing.sh
python3 -B study/device-io/check_recovery.py study/device-io/prefix
python3 -B study/device-io/check_timing.py
```

For the negative controls, keep the corrected timing emulator and the absolute path to this report's directory in PREFIX. Stage an independent 81eb67ea checkout using its own recovery instructions. In that build's source/study/integrated directory run the following.

```bash
for name in wire earlyR
do
    patch -s -o "$name.py" run.py < "$PREFIX/before/$name.diff"
    for size in 62 mms
    do
        DRIVER_ACIA_SIM="$DRIVER_TIMING_SIM" python3 -Bu "$name.py" romwbw "$size" pending "fresh$name"
    done
done
```

The negative controls deliberately exercise old behavior. Inspect the byte order and return marker even if the diagnostic exits successfully. For this campaign the supplementary probes ran separately in the staged tree as rawcheck.py and cancel.py with fresh run tags. Their contents matched the committed run.py and product.py. The wrapper timing.sh collects these commands for reuse. The main campaign was staged before the optional probes were added. The probes are disabled by default. Earlier fixture assembly and escaped input errors were corrected and those attempts excluded. The emulator lab used recovered diagnostic builds with the pinned ROM. The gate patch reproduced the tested ACIA source. A pristine EmulatorKit checkout was unavailable to verify the full rebuild recipe.

## Decision records

Under EDR-0861 submit the [prompt timing method](../../../docs/engineering/decisions/pending/2026-12-29-banked-list-prompt-timing.md) and subsequent [experimental prefix decision](../../../docs/engineering/decisions/pending/2026-12-29-banked-list-raw-prefix.md) for central consolidation. The timing record describes the point before the prefix was selected. The owner retained automatic Skip at eight. The prefix is an implementation choice pending review. No permanent number or risk acceptance is implied.

## Integrated regression and recommendation

The [20 coexistence boots](coexistence/) and [eight provider boots](providers/) passed. All four profiles exercised PIP, DUMP, ASM, GET, driver admission and unload, delayed completion, permanent pending ownership and the maximum COM boundary. The 63K builds retained 512 bytes on cpmsim and 506 in the RomWBW 512-byte slot. The fallback builds retained 62K. The managed terminal delivered 200 ordered bytes with 214 receipts and 200 credits per profile. The old adapter still requires upgrading.

The [fault runs](faults/) passed the four queue and permanent-busy checks, both wrong-media refusals, both SIO stalls, bursts with and without CTC and concurrent and isolated ACIA repeats. The separate ROM-only negative control again produced SIO overrun and BAD INT before Banked loaded. That symptom remains a firmware and emulator limitation. No claim of general hardware detection or overrun immunity follows.

Both saved-log checkers passed. The decision checker could not fetch the central register through the shell. Its validation routine passed all 21 pending candidates against 1,122 central IDs retrieved via GitHub. Seven register tests passed and one was skipped.

Return EA-98-01 for independent replay at this revision. Repeat the ACIA gate, deliberate Skip and Retry, full queue and pending ownership checks before closing the finding. Require separate integration review against the intended main baseline. These results grant no independent disposition on EA-98-01 through EA-98-04.
