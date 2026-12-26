# Q10.3 · Block-free mapped release

26 December 2026. Isolated Banked 1.1 guests with the [Option B harness](../mmsabi/README.md) and expanded cpmsim and RC2014 RomWBW 3.6.0 emulators. [Results](results.txt). Function 190, selector 14 and addresses are trial values.

Ordinary calls use CALL 5 and DE pointing to the experimental block, with selector at offset 47. The dispatcher checks C and active state before inspecting the pointer. When inactive it checks the fixture address AA00h before fetching the selector, and rejects selector 14. During MAP the existing temporarily redirected FD00h routes directly to the active path. It never fetches a selector from application memory. The existing internal owner comparison against SESSIONX remains. No new permanent gateway or ROM edits.

| Mapped call with C=190 | Added banked bytes over mmssig | Gap cp / RC | Release T-states cp / RC |
|---|---:|---:|---:|
| Implicit, any B and DE | 110 | 417 / 444 | 3133 / 3169 |
| Null, DE=0 | 114 | 413 / 440 | 3148 / 3184 |
| Explicit, DE=0 and B=14 | 117 | 410 / 437 | 3159 / 3195 |

The implicit case is a negative control. Calling with INFO at AA00h while mapped actually released the mapping. A PASS for this case means the hazard was reproduced. Null ignores B, demonstrated with A5h. Explicit rejects B=10 or FFh even with DE=0. Its caller uses LD BC,0EBEh followed by LD DE,0 and CALL 0FD00h from high code with a high stack. A zero indicates success. Timing covers setup through the trace marker, excluding workspace destruction and rejection tests.

All six runs retained the parent 21-byte system patch, existing two-byte stub tail, 768-byte switcher, separate 510-byte XSUB and fixed MMS totals of 512 and 492 plus 7 scratch. BIG ran twice per build through FCFFh. Compared with the parent 122-byte Option B addition, the new sizes also reflect using a direct absolute load after checking the single allowed request address. Savings cannot be extrapolated to arbitrary block locations.

## Coverage

Each build runs all 15 services in four phases including the real COUNTER RSX and a synthetic preserving forwarder. Mapped calls bypass page zero. Each phase includes two successful releases. Both guarded clients save and overwrite the entire 192-byte workspace, leave INFO as the selector with owner zero, then restore the saved bytes after checking release. This simulates unusable contents. The high workspace is still physically accessible. The implicit control changes only owner and selector.

Before each explicit release the guest rejects a wrong function, four nonzero pointers including an INFO call and two wrong selectors. Each refusal must leave the redirected gateway intact. A paired marker follows all refusals. After release the guest checks stack and snapshot, then requires rejection of both a repeated blank release and an inactive in-block UNMAP. The second marker confirms both rejections. Eight releases per build give 56 mapped and 16 inactive refusals for each explicit platform. The same four cpmsim snapshot differences persisted as in the parent. RomWBW had none.

These tests do not exercise mismatched internal owners, arbitrary application stacks or packet locations, interrupts during release, nested BDOS, abandonment or physical hardware. SESSIONX is fixed at one. New tests change the generated dispatcher and guest fixture only. No general production approval.

## Reproduce

Follow the parent setup, including its instrumented emulator builds. From tools/studies with assertions enabled and fresh disposable media run

~~~sh
export LOGS="$LAB/free"
bash mmsrelease/run.sh
python3 mmsrelease/report.py free
~~~

Require a final PASS from the report. Inspect the six build logs under LOGS and the assembly, traces and transcripts under integrate-free directories.
