# Who releases the last shell reservation?

26 December 2026 · isolated Z80 experiments · Banked 1.1

A header flag works when the shell completes both updates. On interruption it can report that the shell owns nothing while the manager still refuses to unload it. In the manager variant the reservation itself is the evidence of ownership. A second cleanup clears an already empty slot without decrementing another client's hold.

## Results

| Platform | TPA | B holds stranded at two interruption points | C holds stranded at two interruption points | Extra hold preserved by both |
|---|---:|---:|---:|---|
| cpmsim | 63 KiB | 2 | 0 | Yes |
| cpmsim | 62 KiB | 2 | 0 | Yes |
| RC2014 RomWBW automatic | 63 KiB | 2 | 0 | Yes |
| RC2014 RomWBW forced | 62 KiB | 2 | 0 | Yes |

Across eight emulator sessions, 96 cleanup calls ran in pairs, 24 frames were verified and 16 maximum COM runs completed. Both variants passed the normal chain after recovery. All eight B interruptions needed a manual release. No C interruption needed that intervention.

## What changed

| Property | B · header flag | C · manager reservation |
|---|---:|---:|
| Bank 2 allocation | 768 bytes | 768 bytes |
| Shell frames | 3 × 36 bytes | 3 × 36 bytes |
| Maximum command | 125 characters | 125 characters |
| Service code | 282 bytes | 263 bytes |
| Header bytes still free out of 16 | 13 | 14 |
| CCP hook | 205 bytes | 205 bytes |
| In-place manager overlay | 67 bytes plus two branch operands | 131 bytes |
| Ordinary callbacks on the shell | Available | Displaced |
| Additional common or TPA bytes | 0 | 0 |

These are assembled sizes. The manager overlay replaces existing instructions in place. No execution-time comparison was made. Both build on the [three-level experiment](../2026-12-26-one-shell/README.md), including its private marker and held-lifetime workspace extension. These tests use disposable copies of 1.1 release images. The Bank 2 manager source and dispatcher did not change between 6e72ce14 and 4dec2c0a. The later MMS deployment and its 512-byte resident budget have not been qualified by these images.

B uses byte 2 in the reserved header. It takes an ordinary hold before setting the flag and clears the flag before releasing. CLEAN resets frame and command state, reads the flag and drops at most one count when set. The reset preserves that flag.

C uses the existing test marker at IX+83 bit 7. Function 240 subcode 5 queues a pending callback in IX+2, already a reason for IDLE to refuse removal. For a marked service, subcode 6 clears the slot without invoking a callback. The existing ordinary count at IX+1 is untouched. This demonstrates the semantics of a separate reservation at the cost of the shell's own callback facility. The unmarked control exercises a deferred copy and successful queue and delivery calls. It checks call success only. The manager overlay from 1080h through 1102h assumes the existing dispatch of valid operations 10 through 15 and omits the redundant last comparison against 15. Review internal callers and retain explicit rejection of unknown operations in a production design.

## Reading the evidence

Each command returns through JP 0. The host issues CLEAN at the prompt. Recovery is cooperative. No automatic cleanup was added to the CCP.

| Test | Required observation |
|---|---|
| BEGIN | Busy before cleanup. Unload succeeds after two cleanups. |
| GAPIN | B stops after HOLD before recording ownership. C stops after reserving. |
| GAPOUT | B stops after clearing the flag before RELEASE. C stops just before its single release call. |
| EXTRA | An unrelated ordinary hold remains after two cleanups. FREE balances it and permits unloading. |
| NOACK | A returning fixture exits without claiming its frame. CLEAN twice leaves zero depth and length. |
| PART | The hook drops incomplete text. CLEAN runs as the first subsequent command and removes the frame before another return. |
| MENU | A pending unload is refused. FILES and VIEW run. A maximum COM and mixed-case echo complete before all three frames verify and pop. |
| PLAIN | An unmarked service accepts copy, queue and delivery. Unload and a second maximum COM follow. |

GAPIN and GAPOUT require an extra manual FREE only for B. The expected rejection in those two tests is evidence of failure. The test driver checks the predicted behaviour of each design. A PASS for B means the leak reproduced.

## Limits and recommendation

Carry C forward for a session-bound reservation. The callback substitution is a space experiment. Keep the public operation numbers and callback policy open. A stale CLEAN from a previous session can still clear a new one, since the current command has no invocation identity. Neither design implements automatic cleanup, protection against a late caller, pause and WAKE, or interruption inside a manager operation. Treat those as separate qualification requirements.

Run python3 model.py for a separate host check. The model enumerates every ordinary count from 0 through 255 and every boundary in the update sequence. Plus and minus increment and decrement the count. S and C set and clear the flag or reservation. It tests both orderings for acquire and release, assumes no concurrent modification, stops on a refused increment and runs cleanup twice. Reversing writes can turn a leak into a lost ordinary hold. Counts of model states are not failure probabilities. The final example illustrates the missing session check.

## Reproduce

Use the emulator binaries, ROM, images, tools and SHELL_LAB arrangement described in the one-RSX study. Use the repository at 4dec2c0a and Python 3 with assertions enabled. For each variant create a separate working directory outside this evidence directory. Copy the earlier one-RSX directory's .mac and .py sources and diskdefs there, plus owner.mac and trial.py from this directory. In that working directory run the following, replacing B with C in the second copy.

```sh
python3 three.py
python3 trial.py B
python3 build.py >hashes
python3 run.py cpmsim 63 >c.log
python3 run.py cpmsim 62 >cpmsim62.log
python3 run.py romwbw 63 >romwbw63.log
python3 run.py romwbw 62 >romwbw62.log
```

Check the appropriate B-SHA256SUMS or C-SHA256SUMS from each build directory with shasum -a 256 -c. Run a copy of collect.py in a fresh output directory with the two working directories as arguments, B first. It checks the driver results, marker order and counts and exports console text without redraws. Nonprinting bytes are escaped. Machine banners and console dates can vary.
