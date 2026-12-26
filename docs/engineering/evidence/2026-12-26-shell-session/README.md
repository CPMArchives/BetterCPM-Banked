# Nested shells with callbacks and session-specific cleanup

26 December 2026 · isolated emulator study on main 4dec2c0a and the PR #58 fixtures

A callback can run while a full 125-character command and three shell frames are live. A cleanup request from the preceding session was refused. All 36 bytes in each frame were subsequently verified. In four shell runs the maximum-size program executed eight times, once inside each chain and once after the services unloaded.

| Profile | TPA bytes | Fixed MMS bytes | MMS free before and after | Results |
|---|---:|---:|---:|---|
| cpmsim 63K | 64,512 | 512 | 122,240 | Pass |
| RC2014 RomWBW automatic 63K | 64,512 | 506 | 244,992 | Pass |
| cpmsim 62K factory | 63,488 | Inactive | Not measured | Pass |
| RC2014 RomWBW forced 62K | 63,488 | Inactive | MMS unavailable | Pass |

The 63K profiles use the Phase F source build. The 62K cpmsim control uses the released 1.1 profile. The dual RC disk provides its own 62K fallback. RC activation used only a disposable emulator RAM disk and an unmodified RCZ80_std 3.6.0 ROM. No user media or physical hardware participated.

## Ownership protocol

The single large RSX remains 768 bytes. Its 512-byte carrier has a 76-byte prefix and 409 bytes of code and padding, leaving 27 bytes. State uses two control bytes, two sequence bytes and a test callback counter in the 16-byte header. Frames and line transport retain the earlier layout. The experimental held-lifetime tail is still required.

The manager overlay replaces 131 bytes in place. For the marked test carrier, subcode 7 passes a private request from the transfer window to the routine at carrier offset 0180h. The five bytes are 83h, expected base page, little-endian sequence and operation (1 reserve, 2 close). The manager's deferred-copy field takes value 2 while busy. Ordinary delivery requires value 1. The callback flag and ordinary hold count remain independent. The unmarked copy control still succeeds. This trial assumes the exact test carrier, uses a private marker and gives its helper access to manager state. It is unsuitable for general admission without validating the carrier and separating trusted manager operations from application code.

The counter starts at zero. A reserve requires an idle slot and the exact next nonzero number. Closing the matching session clears the busy field, depth, phase and line length. A repeated matching close is harmless in the tested sequence. Earlier session numbers and different admission pages fail before clearing anything. The tests use predetermined identities, not a general token allocator. Exhaustion at FFFFh follows from the zero check and was not exercised in the emulator. The page is unique only within the current boot. The tag distinguishes requests and does not authenticate the caller. The original byte gate and explicit reset are still private test paths.

## Reading the four transcripts

1. FIRST refuses zero, skipped and duplicate acquisition, queues a callback, refuses a second queue and closes twice. Unload is refused because the callback remains pending.
2. NEXT delivers it exactly once, verifies the counter, rejects replay, begins session 2, rejects session 1 and a wrong page, delivers another callback and checks the count. Unload is refused by the reservation alone.
3. DROP closes session 2 twice. LAST acquires an ordinary hold, opens and closes session 3 twice. Unload remains refused. FREE releases the ordinary count.
4. MENU begins session 4. A pending unload fails. FILES and VIEW fill the stack. VIEW rejects generic copy and session 3 cleanup, delivers callback 3 and checks that the 125-character line remains published. The driver checks the mixed-case echo and each return before unloading.
5. AGAIN opens sequence 1 on the next admission page and rejects cleanup for the old page. The ordinary copy control, another maximum COM and VER /V follow. MMSFREE brackets the active tests.

## Cold startup

The earlier hook overlapped the MMS verifier at 3CF8h. A trial at 3E40h displaced live command-processing code despite zeros on disk. A persistent hook at 1D00h also failed after startup. Both were discarded. The working hook occupies 241 of 256 bytes, including a cold entry. The shell retains the prior paired buffers at 1D00h. The guard is reassembled and matched to the original bytes before relocation. Two 128-byte records at disk offset 9B80h in the disposable primary core hold the relocated guard plus padding and CRC. The cold entry reads them into 1C00h, checks CRC and transfers control. Startup can reuse that area afterward. The fixed MMS slot at D580h remains byte-identical to the production assembly. Both copies of the dual-layout manager and their recovery checksums are updated.

Separate missing-file runs removed MMSINIT.COM on cpmsim and MRECOVER.COM on RC. Both reported the missing command once, reached the editor, reported MMS unavailable and ran the full 63K COM. The first test harness reused a filename variable and waited for the wrong message. The corrected runs are archived. These tests cover a missing command file only. A verifier sector read or CRC error currently branches to ordinary startup without its own diagnostic. That path, the remaining Phase F fault matrix, session rollover, loader-bound identity, automatic abandonment and pause/WAKE remain unqualified.

## Reproduce

Use the tools and environment in the [one-RSX study](../2026-12-26-one-shell/README.md). Set SHELL_LAB to a disposable directory with repo pointing to this tree. Provide bin/cpmsim, bin/rc2014-usb, RCZ80_std.rom and the unpacked 1.1 cpmsim kit. Build live/ with tools/build_banked_tpa.py and the --mms --linear --rom options from the [MMS notes](../../../../src/banked/mms/README.md). The seed here was the 1.0.3 RC2 kit with its 800K drive A replaced in the disposable copy by website/live/drivea-1.0.3.dsk matching the builder's pinned digest. The runner checks full image hashes.

Copy the Python, MAC and diskdefs files from the one-RSX directory into a fresh d/ directory under SHELL_LAB. Add owner.mac from [the comparison](../2026-12-26-shell-owner/) and session.py, control.mac and negative.py from here. In d/ run python3 three.py, python3 session.py and python3 build.py >hashes. Copy that built directory to r62, r63, checkcpmsim and checkromwbw before running any guest. Run each runner in its own directory.

| Directory | Command |
|---|---|
| d | python3 run.py cpmsim 63 >cpmsim63.log |
| d | python3 run.py cpmsim 62 >cpmsim62.log |
| r62 | python3 run.py romwbw 62 >romwbw62.log |
| r63 | python3 run.py romwbw 63 >romwbw63.log |
| checkcpmsim | python3 negative.py && python3 missing.py cpmsim 63 >missing.log |
| checkromwbw | python3 negative.py && python3 missing.py romwbw 63 >missing.log |

Run collect.py in a fresh output directory with assertions enabled. It verifies the logs, memory accounting, assembled fixed slots and binary hashes. The saved transcripts retain the last redraw of each terminal line and escape nonprinting bytes.
