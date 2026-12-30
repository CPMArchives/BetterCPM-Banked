# Q1.1 · Conditional registration trial

**Finding.** The manager can admit a trusted RSX after checking a declaration
and running a bounded initializer. The test covers a serialized foreground
request and a fixed machine profile. It leaves Q1.2 logical binding open.

The source baseline is e18bb190, using the input kit and emulator harness
from [the LIST study](../drivers/README.md). This is an independent build
without the 87-byte LIST experiment. There are no production source changes.

| Profile and command log | BIG before, active and after | Fixed MMS bytes | Free MMS bytes at each sample |
|---|---:|---:|---:|
| [cpmsim MMS](cpmsim-mms.txt) | 64,512 | 512 | 122,240 |
| [RC2014 MMS](romwbw-mms.txt) | 64,512 | 506 | 244,992 |
| [cpmsim fallback](cpmsim-62.txt) | 63,488 | absent | n/a |
| [RC2014 fallback](romwbw-62.txt) | 63,488 | absent | n/a |

## Admission and publication

1. The original BRSX 4 checks run first. A private experimental capability
   value DAADh selects a zero-import wide leaf. The controller carries a
   jump, an eight-byte descriptor and two fixed callback stubs. The descriptor
   supplies magic, version, class, base, span, allowed unit mask and operations.
   The same immutable bytes pass through the original carrier CRC check.
2. After relocation and staged-image comparison, the manager checks the
   descriptor and fixup location against an exact platform table. Only three
   disjoint rows are legal. Equality of approved bases detects competing
   owners under this restriction. An arbitrary range allocator would need
   interval and alias checks.
3. The manager examines live records, then reserves the base while the
   candidate is still excluded from SERIAL. The initializer checks the lease
   and reports a nonempty subset of the advertised mask. Zero or an illegal
   bit calls undo, clears the lease and fails before publication. Both error
   fixtures change a simulated register to 77 decimal and undo restores zero.
4. Success stores the accepted mask in the first workspace byte, clears
   the transient lease and completes the existing CRC, activation and directory
   projection under the same serialized request. The live record now owns
   the whole range until removal. A fresh Function 182 lookup calls the
   provider to read its mask. IOBYTE routing remains outside the trial.

The test observer is an ordinary compact leaf reporting lease, start count,
undo count and simulated register. Its hexadecimal query output uses the
SDK sample's word “counter” for each value, including masks.

## Evidence and boundaries

* An unsupported version, wrapping range, console port, mixed group and
  second RTC provider are refused before initialization. The ordinary group
  member is rolled back. A rejected initializer and a mask outside the
  advertised units cause two undo calls. The existing RTC still responds.
* RTC reports 01h. SIO reports 03h. CTC reports 05h, representing units
  zero and two. Preserving reload is declined, and the old SIO still
  responds. Unloading it frees its range for LATE, reporting 01h.
* The RC2014 runs use stock RCZ80_std 3.6.0 and narrow ACIA decoding
  (-8 instead of -a). With -R the driver reads a valid BCD calendar
  month at C0h. With -c it observes changing counts on CTC channels
  zero and two at 88h and 8Ah and resets each channel. Interrupts are
  disabled at the device. These are short probes on disposable guests.
  The clock is also known to firmware. This proves no exclusive ownership
  with respect to HBIOS.
* The first RTC probe accepted zero seconds even when the device was absent
  on both profiles. The corrected month test excludes zero. Both the
  [63K](absent-mms.txt) and [62K](absent-62.txt) controls omit -R and -c,
  require two refusals, two undo calls, no available service, a cleared
  lease and a working maximum COM. An arbitrary bus still needs stronger
  platform-specific identification.
* SIO is a two-channel fixture in both emulators. A0h is a synthetic
  resource token, with no serial port access. The standard emulator SIO
  conflicts with the console. cpmsim uses fixtures for all three classes.
  No serial transfer, interrupt service or real board is claimed.

## Cost and unresolved issues

The manager occupies 276 bytes in bank 2 at 61E8h–62FBh inclusive. The
cold copy uses the existing verifier region, ending four bytes before the
6300h plan. The number includes the 30-byte resource table and test
instrumentation. Two same-length changes redirect final admission and
group handling. The leaf engine remains 2,044 bytes. The common area,
bridge, BIOS, system, verifier and fixed MMS component records match
baseline. There is no additional TPA or common allocation. Per-byte dispatch
was not modified or timed. Each test driver consumes a 768-byte wide
allocation and one of the existing seven optional admissions.

The study assumes trusted code, immutable resource declarations, working
undo and no nested or interrupt-driven admissions. There is no guarantee
against a hung initializer, failed undo or a provider altering its own
workspace. Drivers have no persistent hardware effect requiring a teardown
callback here. A real design needs a release protocol, firmware ownership,
protected unit metadata and a noncolliding format discriminator. Existing
ordinary leaves using DAADh could otherwise be misclassified. Neither
group activation nor preserving replacement of drivers is supported.
Test combined layouts, including TCAP, before reserving these bytes.

## Repeat on blank emulator copies

Use the prerequisites and inputs described in the LIST study. Export
DRIVER_LAB as described there. From study/drivers build the four unmodified
baselines once. Then run from study/registration in a fresh checkout.

```sh
set -eu
bash build.sh
for platform in cpmsim romwbw
do
    for profile in 62 mms
    do
        python3 -Bu run.py "$platform" "$profile" final
    done
done
for profile in 62 mms
do
    python3 -Bu run.py romwbw "$profile" absent final
done
```

Each run creates a new directory. The MMS test uses an empty emulated MD0
on RC2014. Never use physical media. The log keeps the last 280 characters
of each response. Full local captures are under runs.
