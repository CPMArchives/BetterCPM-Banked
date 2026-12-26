# Inheriting command context across ECP and SUBMIT

26 December 2026 · [Results and representative consoles](results.txt) · [Trial candidate](../../decisions/pending/2026-12-26-ecp-context-trial.md) · [Accepted direction](../../decisions/pending/2026-12-26-ecp-contract-direction.md)

This isolated extension of the [interface study](../2026-12-26-ecp-interface/README.md) compares two ways of accounting for work between editor reads. Both allow four units and two cooperating SUBMIT levels to make boundary cases short. These numbers are test settings. Neither trial charges ordinary COM execution.

| Guest behaviour | A charges fallback attempts | B also charges cooperating SUBMIT launches |
|---|---|---|
| ALPHA resolves to SUBMIT D1, BRAVO to D2, CHARLIE to D3 | Three resolver entries, third launch refused for depth | Two entries, next resolver refused for budget |
| Direct SUBMIT D1 under B | Separate case omitted | Third launch refused for depth |
| Four typed PINGs then SUBMIT TWO on one line under B | Separate case omitted | Launch refused for budget |
| FLOOD resolves to SUBMIT MANY containing five PINGs | Three PINGs succeed | Two PINGs succeed |
| SUBMIT TWO followed by a pending PING | Two submitted PINGs and pending PING succeed, one unit left | All three succeed, zero left |
| LEGACY MANY uses the disk SUBMIT under another name | Four PINGs succeed, fifth refused | Same, no launch charge |
| Fresh PING after refusal | Three units left after entry | Same |
| Private component including three data bytes | 157 of 192 bytes | 171 of 192 bytes |
| SUBMIT growth from 3,937-byte source build | 30 bytes | 52 bytes |

A reduced budget means fewer siblings may complete. There is no cycle in MANY. This matters for legitimate batch jobs. Prefer testing B with an allowance per explicitly typed command, inherited across its automatic descendants. A submitted line or a shell resumption cannot by itself establish fresh user input. Distinguishing typed pending text from generated text requires provenance beyond this fixture.

## What ran

The private component occupies part of 4840h–48FFh in the earlier relocated layout. The XONE input hook grew from 205 to 211 bytes. The context records source, remaining units and script level. Private function 238 with DE=2 returns version 1 in H. L contains source in bits 7–6 (editor, pending, shell, batch in order), level in bits 5–4 and units remaining in bits 3–0. The probe prints L in hex. For example, 03 means the first typed fallback and 42 the next pending fallback. D1 means a first-level batch command with one unit left. The charge precedes opening the resolver. The query synchronizes batch status using the existing active flag. A non-batch observation clears stale level.

The editor entry resets all three fields. A pending acquisition and a shell acquisition retain the counter. SUBMIT calls DE=3 after closing output while its error cleanup can still delete the queue. Denial follows that error path. The displayed line number comes from SUBMIT's existing error handler and can misleadingly suggest a source-line error. LEGACY uses the disk binary after a 3,419-byte prefix comparison with the source build. Its depth stays zero. This fixture tracks queue replacement, with no parent script stack. Uncooperative script-only chains can bypass both checks. The notification is a private convention without caller verification.

Each profile runs a maximum COM through four live XONE frames, restores all four, checks a 127-byte replacement and runs a maximum COM again. Four frames are a stress configuration. The earlier audit rechecks duplicate replies, literal replacement, batch cancellation and legal later fallback using a separate disk. Verification compares normalized audit output to the policy build and checks common component metadata and memory maps. The tests do not qualify physical hardware, complete MMS or association integration, per-task isolation, all five response outcomes, asynchronous Ctrl-C or a general cancellation protocol.

## Reproduction

Follow the linked interface study through its policy builds and audits, using the pinned revisions from the coexistence study. Keep ECP_PLATFORM set. Run bash reproduce.sh with the absolute path to that disposable policy directory. The script creates a fresh lab, runs profiles serially with generous timeouts, then verifies both variants. The original runs used concurrent guests with shorter waits in A. The saved results include both cpmsim 63K consoles with editor redraws collapsed and a summary for each profile.
