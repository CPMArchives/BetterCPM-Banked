# PR #98 recovery retest

Historical procedure. Use the [current LIST controls and tests](prefix/HANDOFF.md) for the new trial.

This report describes the earlier 3e6a1a5f trial. The [follow-up](intervention/README.md) establishes that its R and S could both be queued before the prompt. Its zero-byte burst result cannot prove deliberate Skip.

29 December 2026 · Developer evidence · **Hold for independent Engineering Assurance.** No merge, publication, ABI approval or acceptance of residual risk.

The source parent is the reviewed PR head 2768b4b7. The staged build used 6aebccdb from PR #111. A second build overlaid the driver sources and two builder scripts directly onto the main revision assessed by EA, f4a66c59. All four system disks, all six provider disks and all four final manifests matched. An intermediate blank-line cleanup changed the menu source digest only. The [hashes](recovery/images.sha256) and [installed providers](recovery/packages.txt) identify the tested builds. The release defaults are unchanged.

| Platform | Maximum COM | MMS resident | Coexistence boots | Provider boots |
|---|---:|---:|---:|---:|
| cpmsim 62K | 63,488 | fallback | 4 | 1 |
| cpmsim 63K | 64,512 | 512 of 512 | 4 | 1 |
| RomWBW 62K | 63,488 | fallback | 6 | 3 |
| RomWBW 63K | 64,512 | 506 of 512 | 6 | 3 |

## EA-98-01

The guest asks for R or S when LIST cannot progress. Raw mode accepts either case and preserves unrelated keys for the caller. If eight keys fill the queue, the trial announces Skip and returns without consuming another key. Skip suppresses subsequent output until resume or warm return. It cannot undo a byte already accepted. A pending write retains its original provider and is polled before another write. Permanent pending prevents unbind and unload. A late completion releases the transaction without resending its byte.

All four profiles exercised PIP continuation, preservation of a typed C in the next command, Retry, Skip, delayed completion and permanent pending. The managed terminal can send Ctrl-] then S directly when its separate operator socket is unavailable. This assumes the serial path itself still works.

## EA-98-02

The managed adapter now waits for 1E 2E after each physical byte. Only 1E 2B returns a logical credit. Literal 1D is doubled. The receiver still holds up to eight logical bytes. Existing adapters must understand the new receipt. A slower transfer is the cost of avoiding reliance on host scheduling.

Each profile delivered 200 ordered bytes with 214 receipts and 200 credits. Retry and Skip worked at eight outstanding bytes. Both RomWBW sizes repeated the test under concurrent load with the ACIA overrun detector enabled. The original byte-128 failure had no overrun trace, so its historical cause remains uncertain.

## EA-98-03

Both ACIA boots with the SIO disk refused SIOB registration and DVR B and ran VER /V. The provider checks the pinned SIO status bits at startup and before output. Keep separate disks. This signature cannot identify arbitrary boards or establish exclusive CTC vector ownership.

## EA-98-04

The ROM-only control sent R, S and Ctrl-C at the boot selector with no OS disk attached. The emulated SIO reported overrun on 03h and the ROM emitted 676 BAD INT @054B messages in six seconds. The same symptom can therefore occur before Banked boots. This does not establish physical hardware behavior.

The driver build resets the SIO external status latch before enabling interrupts at the HBIOS call. At each TPA size the stalled printer accepted exactly one Z after readiness returned and the operator retried, both with no early input and with an early R. The burst delivered R then S, recorded the 03h overrun and returned to a working prompt. Both diagnostic runs recorded an interrupt mask of 04h clearing the error bit from 06h to 02h. VER /V succeeded. No extra byte followed Aa.

**Acceptance difference for EA.** The original assessment expected a Z in all three cases after readiness returned. The repaired guest accepts S as an explicit Skip while the device is still blocked. Delivering Z afterward would contradict that instruction. The burst test therefore requires zero additional bytes. The two Retry controls each require exactly one. This interpretation remains subject to independent review.

## Reproduction and evidence

Run `python3 -B study/device-io/check_recovery.py` to check the saved logs. They include the four-profile matrix, two traced ACIA repeats, two wrong-media boots, two stalled-output boots with two requests each, two overrun boots and the ROM control. The core suite retains the original DRI applications, repeated GET, guard boundaries, unload refusals, timer presence and absence, and memory checks.

The first 62K cpmsim pending run and three retries missed AUX output at the observation deadline. A delayed Z appeared in one run. The emulator shares host pipes. The retained positive tests isolate the pipes in a disposable emulator copy. Both sizes passed pending and exact output with this isolation. The original failed capture is excluded from the pass count. No conclusion about its exact cause follows.

Use the kit and lab described in README.md. Build from a clean checkout with the corrected monitor staged by build.sh. Use absolute paths and a fresh output directory. The private AUX option targets the tested z80pack binary and checks both path strings before changing its disposable copy.

```bash
export DRIVER_LAB KIT EMULATORKIT SCRATCH
ln -s "$KIT" study/drivers/inputs
bash study/device-io/build.sh "$KIT" | tee "$SCRATCH/build.log"
export DRIVER_PRODUCT="$(sed -n 's/^Output root //p' "$SCRATCH/build.log")"
export DRIVER_SIO_SIM="$SCRATCH/sio" DRIVER_FAULT_SIM="$SCRATCH/fault"
bash tools/rc2014/build-usb.sh "$EMULATORKIT" "$DRIVER_SIO_SIM" --sio-panel
bash tools/rc2014/build-usb.sh "$EMULATORKIT" "$DRIVER_FAULT_SIM" --driver-faults
PRIVATE_DRIVER_AUX=1 bash study/device-io/recovery.sh
```

An initial diagnostic rebuild reused stale object files with the same timestamp. Those two runs failed to activate the stall and are excluded. Forcing compilation of rc2014.c, acia.c and z80sio.c restored the injection. The runner now checks for the trace format before starting a stall or burst.

The tests used the recovered EmulatorKit lab and diagnostic builds, including a rebuilt tracing variant, with the pinned RCZ80_std ROM. The fresh-checkout wrapper combines the individually exercised stages. The original EmulatorKit Git checkout was unavailable for a clean rebuild from its pinned commit. No hardware tests were performed.
