# Shell recovery after an interrupted handoff

26 December 2026 · Banked 1.1 · isolated diagnostic fixtures

The three-level service can report an empty stack and still refuse unloading. The only hold in the first test comes from MISS. After the failed return to the absent NOSHELL.COM, EMPTY reads zero length and zero depth. Unloading XONE fails. A separate RECOVER command resets the state and releases one hold. Unloading then succeeds. This reproduces an abandoned hold independently of any competing client.

## Failure paths

| Fixture | Action before warm return | Observed on return |
|---|---|---|
| MISS | Commit a frame naming an absent shell | CCP reports a command error. The next take clears the frame. |
| REFUSE | Reload a fixture that exits without acknowledging its frame | One NO CLAIM message, then zero depth. |
| STAGE | Write four of 36 frame bytes without committing | The next take clears the incomplete frame. |
| HALFLINE | Commit a frame and append A without publishing the line | The CCP drops the incomplete text and reaches the prompt with one frame. Running EMPTY then triggers the delayed REFUSE return. |

The expected negative assertion PROBE FAILED EMPTY occurs once per transcript during HALFLINE. EMPTY checks the line first and depth second. The hook clears the line before editing. The second NO CLAIM follows this unrelated command. The original test oracle expected only one NO CLAIM and failed. The revised check requires both messages in order. The guest implementation was unchanged.

The three-level one.mac entry 132 resets on a pending take or partial frame. Entry 133 clears control state. Neither releases the manager hold. The hook's DROP path clears only text. The application normally releases the hold after the last acknowledged pop. The failure cases bypass that code.

## What the recovery control establishes

Repeat each of the four cases with one additional hold acquired by EXTRA. Unload must fail before RECOVER and again after it. EMPTY must now pass. FREE releases the remaining count and unload succeeds. This demonstrates balanced arithmetic only. HOLD and RELEASE in src/banked/rsx-leaf.mac use a count without caller identity. The test harness knows when it owes one release. Calling RECOVER again could consume the other client's hold. Never install this diagnostic as a user command.

Each profile ends with a new load, a normal MENU, FILES and VIEW chain, verification of all three 36-byte frames, successful unload and another maximum COM. VER /V brackets the session. These probes use deliberate warm returns, not external resets, power loss or arbitrary instruction interruption.

## Reproduction

Follow the [one-RSX setup](../2026-12-26-one-shell/README.md) in a clean disposable copy. Run python3 three.py, then copy faults.py here into that working copy and run python3 faults.py before python3 build.py. Run the four platform and size combinations from the earlier study. The service, manager and CCP hook are unchanged. Logs here remove terminal redraws and retain the command and output lines. The trial uses fixed A0 names and the experimental large workspace. No automatic repair code or production ABI was tested.

Run python3 check.py to verify the stored transcripts independently. Each of the four original runs reached the final VER before failing the outdated NO CLAIM count. The independent check on those runs verifies both occurrences, all nine expected unload refusals per profile, the five controlled recoveries per profile and the subsequent normal chain. Passing this check means the failure modes reproduced.

| Profile | Controlled recoveries | Additional hold trials | Maximum COM executions |
|---|---:|---:|---:|
| cpmsim 63 KiB | 5 | 4 | 2 |
| cpmsim 62 KiB | 5 | 4 | 2 |
| RC2014 RomWBW automatic 63 KiB | 5 | 4 | 2 |
| RC2014 RomWBW forced 62 KiB | 5 | 4 | 2 |
