# Loadable driver build and emulator qualification

For the integrated driver, shell, ECP, file association and TCAP trial see the [developer handoff](combined/HANDOFF.md).

For the latest EA-98-01 correction see the [requalification handoff](prefix/HANDOFF.md). During a raw LIST question press **Ctrl-] then R** to retry or **Ctrl-] then S** to skip. Use the prefix for each reply. Bare letters go to the application. Double Ctrl-] to enter one literal prefix during the question. The eighth saved key triggers an announced automatic Skip and intended output may be lost. Managed terminal framing is unchanged.

The reports below describe earlier builds.

For the subsequent input ownership investigation and updated behavior, see [LIST intervention](intervention/README.md).

For the PR #98 recovery changes, test instructions and current developer results, see [Recovery](RECOVERY.md). The original test table below describes the pre-repair baseline.

The optional BASIC image target builds the driver-aware OS, DVR.COM and loadable RSX 2.0 packages from [production sources](../../src/banked/drivers). Existing release targets and boot defaults stay unchanged. The tested source baseline includes the monitor repair from [PR #111](https://github.com/CPMArchives/BetterCPM-Banked/pull/111). This is a development build for the specified emulator profiles. The packages use private register and workspace offsets. Keep them with their matching system image.

| Guest | Maximum COM | MMS resident | Test logs |
|---|---:|---:|---|
| cpmsim 63K | 64,512 | 512 | [Printer and auxiliary](evidence/cpmsim-mms-port.txt) |
| cpmsim 62K | 63,488 | absent | [Printer and auxiliary](evidence/cpmsim-62-port.txt) |
| RomWBW 63K | 64,512 | 506 | [CTC](evidence/romwbw-mms-irq.txt) · [CTC omitted](evidence/romwbw-mms-noirq.txt) · [SIO and CTC](evidence/romwbw-mms-sio.txt) |
| RomWBW 62K | 63,488 | absent | [CTC](evidence/romwbw-62-irq.txt) · [CTC omitted](evidence/romwbw-62-noirq.txt) · [SIO and CTC](evidence/romwbw-62-sio.txt) |

The four linked system disks before packaging match the SHA-256 values from the [20-run compatibility campaign](../coexistence/README.md). Those tests covered Retry/Skip on managed links, original DRI programs, memory boundaries and monitor operations. The eight additional boots exercise the new packages and utility. Each uses fresh media. The tests add transient clients, original DRI programs and test data to a copy of the selected image. The 63K tests compare all 512 fixed bytes including padding and check free memory before and after. The 62K tests use separate fallback builds.

## Selecting a route

Use the matching disk in the providers directory. On cpmsim, drivers.img includes PORT.RSX for the file-backed printer and auxiliary outputs. On the RC2014 ACIA console use drivers.img with the CTC enabled. On the separate SIO emulator use sio.img. Never copy SIOB.RSX to an ACIA machine. Its ports overlap the ACIA console. SIO B requires the firmware to have configured both channels and selected A for the terminal.

On the SIO image run these commands with a file of your choice.

```text
RSX LOAD SIOB
DVR B
PIP LST:=NOTE.TXT
DVR X
RSX UNLOAD SIOB
```

On cpmsim use PORT in place of SIOB. DVR A selects printer output, DVR B selects auxiliary output, and DVR X explicitly selects the screen. Binding occurs before the IOBYTE change. The SIO provider rejects A. The test checks exact B output from BIOS LIST, BDOS function 5 and unmodified DRI PIP, excluding firmware traffic captured before the test. It also checks that a bound driver cannot unload.

TIME.RSX exports TIME version 1. Load it first on the 63K RC2014 image so that its code stays below the remapped window. See the [SDK client](../../sdk/banked/client.mac) for function 182 lookup. The service returns BCD seconds in L or FFh on failure. The cpmsim profile uses rtc80. RomWBW uses HBIOS GETTIM.

## Interrupt contract

CTCH.RSX exports CTCH version 1 on the RC2014 profile. It requires exclusive use of the CTC vector register and channel 3. Pass the period constant in E. Values below 32 select 32. The provider uses a 256 prescaler and a private IM2 vector in its workspace. The handler counts three interrupts, then leaves interrupts disabled for teardown. A bounded wait can return fewer ticks. The emulator's non-daisy vector ends the request with FFh without reading console data. Only the tested gate with interrupts disabled and IM1 on entry is supported. The provider resets channel 3, restores IM1 and I, and releases its state before returning. It never leaves an interrupt handler pointing into an unmapped bank.

Each ticks command makes five requests using several constants. The positive runs require three interrupts per request. The negative runs omit the emulator CTC with the same driver installed and require zero. The expected FAIL after unloading CTCH verifies that lookup no longer succeeds. The SIO runs include a batch between two output operations with B bound. This qualifies bounded, interrupt-driven service. It does not qualify free-running timers across bank switches, simultaneous interrupt sources, SIO receive, physical boards or peripherals absent from cpmsim.

## Reproduction

Use the [input kit and DRIVER_LAB](../drivers/README.md), a clean disposable MD0 and Python assertions. From the repository root run `bash study/device-io/build.sh /absolute/path/to/kit`. This uses the PR #111 source commit and overlays the driver target, including on an older study branch. On a checkout with the corrected monitor the single-target equivalent is `python3 -B tools/build_banked_drivers.py romwbw-63 KIT OUTPUT`. Choose cpmsim or romwbw and suffix -62 or -63. Use a fresh output outside the checkout.

Build the alternate emulator with `bash tools/rc2014/build-usb.sh EMULATORKIT_CHECKOUT OUTPUT --sio-panel`. The pinned emulator normally returns 78h on an undriven front-panel port. The test adapter returns zero at port 0 and records the headless second terminal in channel-b.bin. It leaves the SIO, CTC and CPU implementations and stock RCZ80_std ROM unchanged. The SIO runs use -s instead of -8. The default build uses neither test modification.

Set DRIVER_PRODUCT to the four-target output root and DRIVER_SIO_SIM to the absolute alternate emulator executable. From study/device-io run `bash product.sh fresh` using a new tag per campaign. Recheck the saved results with `python3 -B verify.py`.
