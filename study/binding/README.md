# Q1.2 · Logical device binding in Banked

**Scope.** Isolated BASIC emulator builds from e18bb190 with the Q1.1
admission experiment and the TCAP reserved-name checks. The branch
adds no production interface. D controls selection. E lets the user name
a target and redirect a caller by changing that name's destination.

| Profile | Live log | Startup log | Maximum COM | Fixed MMS | Free at all live samples |
|---|---|---|---:|---:|---:|
| cpmsim 63K | [Live](cpmsim-mms.txt) | [Boot](saved-cpmsim-mms.txt) | 64,512 | 512 | 122,240 |
| RomWBW 63K | [Live](romwbw-mms.txt) | [Boot](saved-romwbw-mms.txt) | 64,512 | 506 | 244,992 |
| cpmsim 62K | [Live](cpmsim-62.txt) | [Boot](saved-cpmsim-62.txt) | 63,488 | absent | n/a |
| RomWBW 62K | [Live](romwbw-62.txt) | [Boot](saved-romwbw-62.txt) | 63,488 | absent | n/a |

## Policy observations

* CLOCK starts disabled (5). AUTO is opt-in. It returns 0 when empty, 1 or
  2 for the sole eligible clock and 3 for ambiguity. ONE then TWO yields
  ambiguity. Removing ONE and admitting it again after TWO gives the same
  result. PREFER selects ONE. If only TWO is present the preference stays
  unavailable (4) until changed. OTHER selects TWO. Invalid requests leave
  the previous setting intact. This tests selection only, without reading time.
* A serial controller declares two channels. Registration leaves the
  console and current list output alone. FIRST and SECOND set the extended
  target, and LIST separately selects the trial route (IOBYTE bits 7–6
  equal 10). The standard CRT and NUL routes are exercised. No auxiliary
  serial transmission is claimed.
* WRITE sends uppercase A through BDOS 5 and lowercase a through direct
  BIOS LIST. The standard display route produces Aa. Synthetic channels
  return the byte plus one or two through the existing console transmitter,
  giving Bb or Cc. IOBYTEST writes 81h directly to page zero, calls BIOS,
  restores 41h, then jumps to 0000h. The following WRITE must produce Aa.
  The tests cover these specific selectors and warm returns only.
* Two independent aliases HARDCPYA and TERMINAL hold channel identifiers.
  The fixture accepts exactly eight uppercase letters per name. Values 4
  and 5 from ATTACH and USEEXTRA are references to those rows. Unchanged
  WRITE follows HARDCPYA from channel 1 to 2 and back. An unknown name,
  malformed name and third entry are rejected. The caller uses a device-only
  lookup, with no changes to disk or named-directory parsing.
* With TERMINAL selected, removing BOTH invalidates the route. HALF
  advertises only the first unit. No silent substitution takes place.
  A refused reassignment leaves the previous valid route intact. This
  profile keys serial units by class and channel on a single permitted
  controller. It cannot distinguish replacement hardware at the same port.
* Replay tests install a startup script on a separate disk copy before
  boot. The preferred clock is missing and the alternate is present.
  A named printer assignment is restored, then redirected live. This
  demonstrates replay only. CONFIG editing, atomic saves and persistence
  of arbitrary aliases across upgrades remain open.

## Linked costs

| Addition | Bank | Bytes |
|---|---:|---:|
| Clock decisions and target selection | 2 | 140 |
| Printer lookup and dispatch | 2 | 122 |
| Name handling and two rows | 2 | 143 |
| Device gateway | 0 | 40 |
| BIOS LIST and character-service growth | 0 | 11 |
| **Binding total** | | **456** |

The registration engine adds 275 bytes, bringing registration plus binding
to 731 bytes. D alone used 304 binding bytes in the earlier control,
so E added 152 bytes in this implementation. Registration and binding
use existing private space. The 2,044-byte leaf engine retains its size.
The original 87-byte LIST trial is superseded here. The ordinary common
area, bank bridge, fixed MMS and system component records match the controls.
The shared selector table and test carrier format are private to the trial.

The initial registration block at 61DCh conflicted with the last eight
bytes of TCAP name checking. Removing the Q1.1 instrumentation puts the
registration block at 61E8h–62FAh. The extended verifier ends at 61E3h.
A dummy TCAP service must be rejected. No full terminal package was linked.
The remaining gaps are small. Production layout needs another review.

## Risks and recommendation

Resolve automatically only where the OS permits it and the result is
unambiguous. Preserve explicit choices across temporary loss. A second
eligible provider changes AUTO from unique to ambiguous, which could
interrupt a client. Decide whether active users require pinning before
deployment. Keep names optional and separate from path syntax.

The private policy uses a serialized scan on each write. The service
returns a transformed byte through a shared test cell and a private
gateway. There is no concurrency, interrupt handling or speed guarantee.
The printer status query refuses an unavailable target, but legacy writes
then produce no output. That is potential data loss. LSTST, error reporting,
ownership during removal and safe teardown require further work. The tests
do not qualify console reassignment, RDR, PUN, CTC timer routing, actual
serial peripherals, or a third-party ABI.

## Reproduce

Prepare the four unmodified baselines and DRIVER_LAB as described in the
[LIST study](../drivers/README.md). From study/binding in a fresh checkout,
use disposable emulator disks and a blank virtual MD0.

```sh
set -eu
bash build.sh
for p in cpmsim romwbw
do
    for k in 62 mms
    do
        python3 -Bu run.py "$p" "$k" tc > "tc-$p-$k.log"
        python3 -Bu run.py "$p" "$k" saved tc > "saved-$p-$k.log"
    done
done
python3 validate.py
```

The private tools use BDOS 181 subfunction 45h with D=90h and E as
operation. Named requests copy eight bytes from 0200h. Commands in the
logs are fixture programs, not shipped commands. The test keeps the last
280 characters of long responses. Complete captures are local to each run.
