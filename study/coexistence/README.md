# Drivers with the corrected monitor and CPX

This campaign uses the [PR #111 merge](https://github.com/CPMArchives/BetterCPM-Banked/commit/6aebccdbff82759a68ac6fe455a910ff11349d4c), including the EA-111-01 repair, as the system source. The [earlier integrated study](../integrated/README.md) remains a historical comparison. The staging script overlays the changed study files on a private copy. No production source, ROM or release image changes.

## Runtime memory conflict

The old queue overlapped the new monitor window at 4EFDh. The old waiter encroached on CPX dispatch at 05E8h and the old retry helper reached the CPX monitor hook at 16F5h. Static placement checks caught these conflicts.

Two attempted placements passed linking but failed with MMS active. The first queue at 13F0h produced unsolicited console input. Moving the queue alone left the retry helper at 12E2h, where a missing operator prompt and dropped test output exposed the second collision. The MMS installer copies code into the following bank 0 ranges at activation. Each range includes both endpoints.

| Platform | Dispatch patch | Warm return stub |
|---|---|---|
| cpmsim | 13E8h–13FBh | 12F4h–12FFh |
| RomWBW | 13E8h–13FFh | 12D8h–12FAh |

The 27-byte trial retry helper ended at 12FCh. Both installers overwrote part of it. The final bank 0 waiter uses 0580h–05D8h, the nine-byte queue uses 05DAh–05E2h and the 18-byte retry helper uses 16E2h–16F3h. The helper counts three attempts per attended interval and eight per automatic interval. The injected clock, cancellation and elapsed-time experiments from earlier studies are outside this profile.

[layout.py](layout.py) derives both destinations and lengths from the two installer block copies in each image. It also compares CPX and monitor component records with unmodified controls built from the same sources. Running it on the two failed builds rejected the 13F0h queue and 12E2h helper respectively. [Final audit](evidence/layout.txt).

## Coverage

| Profile | Largest COM | MMS fixed bytes | Core and monitor | Managed recovery | Pending transfer | Live clock |
|---|---:|---:|---|---|---|---|
| cpmsim 63K | 64,512 | 512 | [Log](evidence/cpmsim-mms-core.txt) | [Log](evidence/cpmsim-mms-recovery.txt) | [Log](evidence/cpmsim-mms-pending.txt) | [Log](evidence/cpmsim-mms-clock.txt) |
| cpmsim 62K | 63,488 | absent | [Log](evidence/cpmsim-62-core.txt) | [Log](evidence/cpmsim-62-recovery.txt) | [Log](evidence/cpmsim-62-pending.txt) | [Log](evidence/cpmsim-62-clock.txt) |
| RomWBW 63K | 64,512 | 506 | [Log](evidence/romwbw-mms-core.txt) | [Log](evidence/romwbw-mms-recovery.txt) | [Log](evidence/romwbw-mms-pending.txt) | [Log](evidence/romwbw-mms-clock.txt) |
| RomWBW 62K | 63,488 | absent | [Log](evidence/romwbw-62-core.txt) | [Log](evidence/romwbw-62-recovery.txt) | [Log](evidence/romwbw-62-pending.txt) | [Log](evidence/romwbw-62-clock.txt) |

The core test keeps three providers loaded and a virtual counter armed during two GET, PEEK and VER cycles. Both reads must show LINE-ONE at 0100h. GET must refuse writes below 0100h and beyond the available space. Original DRI PIP, ED, ASM, DDT and DUMP exercise the same guest. The runner checks the binaries and resulting files. The managed tests cover full input, Retry, Skip, resume and a pending write across warm return. The ordinary console bypasses framing. These are developer tests on BASIC profiles and separate fallback boots. They do not establish automatic fallback, full CPX replacement behavior or independent release qualification.

## RC2014 peripherals

The additional CTCH provider uses timer channel 3 at 8Bh. It programs a time constant of 197 with a 256 prescaler and controller interrupts off. A change in the count within 256 polls indicates activity. The test checks refusal of removal while active, resets the channel, unloads the provider and reruns the maximum COM. With the emulator's CTC omitted, the identical driver must return the no-change result. This checks the emulated register path. It does not measure frequency, qualify interrupt delivery or prove that an arbitrary port is safe to use.

| RomWBW | Device enabled | Device omitted | Disk comparison |
|---|---|---|---|
| 63K | [Timer](evidence/romwbw-mms-timer.txt) | [Control](evidence/romwbw-mms-absent.txt) | [Comparison](evidence/romwbw-mms-comparison.txt) |
| 62K | [Timer](evidence/romwbw-62-timer.txt) | [Control](evidence/romwbw-62-absent.txt) | [Comparison](evidence/romwbw-62-comparison.txt) |

[compare.py](compare.py) compares the 512-byte providers and every byte of the two input disks. Only the expected return byte in START.COM differs. The provider is deliberately loaded even in the negative control to test its polling operation. Presence detection at registration remains outside this test.

The [standard ACIA run](evidence/acia.txt) reached the boot selector. The [alternate SIO run](evidence/sio.txt) identified both channels and announced console unit 1. The attached terminal received no boot selector within 210 seconds. The run ended before Banked could load a driver. This leaves actual SIO I/O unqualified. The core tests still exercise two software channels and the cpmsim pending run checks two distinct emulator output files.

## Reproduction

Supply the [private kit and emulator directories](../drivers/README.md) and fetch the PR #111 merge commit. From this directory run `bash campaign.sh` with Python assertions enabled. The script uses disposable media and requires an empty emulated MD0. The private output path is printed on startup. Run `python3 -B verify.py evidence` here to audit the saved logs. To repeat the separate firmware probes from the staged study/integrated directory use `python3 -B serial.py standard -8` and `python3 -B serial.py alternate -s`. The second command reports a timeout if the boot selector is unreachable.
