# System-page ownership for the RomWBW receive bridge

26 December 2026. Isolated BetterCP/M Banked 1.1 RCZ80_std 3.6.0 and expanded cpmsim tests. [Results](results.txt) · [Prior switcher trial](../mmsirqswitch)

## Finding

The tested 63K RC image can reserve the 155 bytes in two existing system-page slots. The reservation is explicit in this study only. Shipping builders and ROM are unchanged. The fixed MMS charge stays at 492 + 7 bytes on RC and 512 on cpmsim. The RC system page separately commits 155 bytes. Counting both together gives 654 bytes. The 768-byte application switcher, TPA and pool reservation do not grow.

| Page 63, inclusive addresses | Role | Bytes |
|---|---|---:|
| F603–F61A | Existing COLD marker refresh | 24 |
| F61B–F63B | New receiver | 33 |
| F63C–F63F | Before fixed RECORD at F640 | 4 |
| FCA2–FCC1 | System guard and stack | 32 |
| FCC2–FCFF | Before new entry | 62 |
| FD00–FD79 | Entry, return, state and vector | 122 |
| FD7A–FD8B | Before existing FD8C jump | 18 |

The 4 and 18 bytes are separate. The 62 bytes before FD00 are potential common-area growth, subject to other claims. The ABI 1 packed-name rule in tools/build_banked.py would add 256 bytes to the current FCA2 guard location. That hypothetical layout conflicts and is rejected. No ABI 1 boot was attempted.

## Ownership evidence

The RC63 [profile](../../../profiles/tpa63/rc2014) installs 0400h bytes at F400h and 00CAh at FD00h. Its switch.mac pads to RECORD and landing.mac pads to FD8C. The same numeric FD00 in the application view occupies another physical page. The profile's services mapping can expose the system spans at 761B–763B and 7D00–7D79. Future component placement must exclude those aliases too. The installer also uses 7D00 with the application page selected. The page identity matters.

layout.py assembles the original switch, landing and installation sources against pinned profile symbols and compares the resulting bytes with the disposable image inputs. It then inserts the prior COLD code, split receiver and three redirections into in-memory assembly sources. observe.py requires byte equality with the earlier patched image before installing those assembled blocks. No separate loader or additional bank is involved.

The existing volume limit FDCA alone would allow a later guard to cross FD00. The study requires guard + 32 <= FD00, checks adjacent intervals and fixes RECORD and landing addresses. Synthetic tests reject a one-byte common overrun, packed-name expansion, longer COLD refresh, receiver overflow, entry overflow two moved anchors and two service-window aliases. Exact boundary checks pass. These simulated interval tests do not replace a full production link map.

## Execution

Two paired runs used fresh disposable images. The second issued COLD after the regression workload, verified that MMS was unavailable, reinstalled it, confirmed discovery and reran BIG before exercising reception. This tests bridge persistence through COLD with explicit MMS reinstallation. Each platform passed five BIG checks across its two runs, all through FCFFh, with the 15 service markers, RSX exercises and BIOS checks. Each RC run received 96/96 burst characters, including 32/32 at the fastest rate. cpmsim used its unchanged timer control. The receiver placement applies only to RC.

The emulator recorded CPU stores to physical page 63 offsets corresponding to F603–F63F and FCA2–FDC9 through all four mapping windows. The reporter distinguishes pre-install activity and installation copies from later stores. Per RC boot there were 101 complete bridge state cycles, each saving SP to FD74–75, updating the I restore operand at FD68 and setting then clearing FD73. No other post-install writes occurred outside the guard/stack in those observed ranges. FD68 is writable code. A read-only placement would break the design. The early pre-install stores near FDC8 lie outside the proposed regions.

This evidence is limited to the selected 63K profile, emulator CPU paths and workloads. Other firmware, hardware DMA, exhaustive RSX placement, abnormal exits, stack extremes and interrupt handoff latency remain outside this placement test. The production builder would need to enforce the same exclusions and report the slots as occupied.

## Repeat

Use the parent mmsirqswitch setup including its generated build/rc.sh and ch375.h. From tools/studies with fresh prefixes and optional study variables unset, run the following.

```sh
python3 mmsirqspace/layout.py
bash mmsirqspace/build.sh
bash mmsirqspace/run.sh ia1
RESTART=1 bash mmsirqspace/run.sh ia2
python3 mmsirqspace/report.py
```
