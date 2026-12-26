# Q9 Option D · Interruptible serialized owner accounting

An isolated reporting client completed one traversal while servicing maskable interrupts on both expanded emulator profiles. The [previous DI experiment](../mmspause/README.md) lost 15 of 16 bytes on the RC2014 ACIA. Here all 16 arrived in order. A second experiment extended the burst to 128 bytes, long enough to overlap a scheduled timer request. All bytes were captured before return.

## Measurements

Each cell gives report time in ms at a reference 7.372 MHz. The first pair of columns uses the same single-key stimulus as the earlier study. The last two columns include extra guest queue verification. The 16 and 128 character reports follow the single-key report on the same fixture. Treat these as observations, without a hard timing bound.

| Profile and objects | Prior DI, key | Interruptible, key | 16 characters | 128 characters |
|---|---:|---:|---:|---:|
| cpmsim 1,024 | 173.948 | 175.693 | 174.526 | 177.556 |
| cpmsim 4,590 | 749.571 | 757.132 | 755.965 | 758.995 |
| RCZ80 1,024 | 155.562 | 156.201 | 155.978 | 163.587 |
| RCZ80 4,590 | 668.470 | 671.049 | 670.825 | 678.398 |

Totals exclude polling controls and include both boot cycles in each of two final runs per platform. Each platform had 16 measured scans.

| Profile | Bytes read / injected | Timer acknowledgments / scheduled | Refused nested entries | Longest input delay | Longest timer acknowledgment delay |
|---|---:|---:|---:|---:|---:|
| cpmsim | 584 / 584 | 736 / 736 | 736 | 8.106 ms | 1.879 ms |
| RCZ80 | 584 / 584 | 658 / 658 | 1,242 | 0.0491 ms | 0.0359 ms |

Input delay runs from injection marker to guest receive marker. Acknowledgment delay includes draining the receiver. The guest validated the queue after each scan, checked guards and verified the owner rows after each report pair. The existing fixture suite, workspace restoration checks and four BIG loads per run passed. BIG reached FCFFh from 0100h. The storage service and overlay use 2,998 bytes each platform, excluding cpmsim's separate 72-byte helper at 13B8h–13FFh. Two bytes remain before that helper. RC has 74 bytes left. The fixed slot remains 512 bytes on cpmsim and 492 plus seven scratch bytes on RC.

## Mechanism

The transient utility borrows the D000h–D3FFh area of its own TPA in addition to the C000h owner table. It fills a 257-byte IM 2 vector table pointing to D1D1h, copies a handler, guard and receive loop into common RAM and uses a high stack. It saves I, restores it and selects the lab's IM 1 return convention. A private entry at D280h acquires a byte lock under DI, enables interrupts and joins the existing gateway at its bank-select instruction, skipping its initial DI. It returns via the existing mapping restoration code. The caller masks interrupts before releasing the lock.

The handler touches no switched data. It attempts function 11 (FREEALL) through the locked entry and records carry refusal before dispatch or any bank change. It reads input into a transient queue, acknowledges the test interrupt and restores its borrowed registers. No other MMS client runs. This demonstrates exclusion for cooperating callers through this entry. Direct calls to the original gateway bypass the lock. A production design must enforce exclusion at every supported entry.

The naive cpmsim run exceeded the 9,000,000 T watchdog during the second 1,024-object report. Inspection showed that BURST temporarily makes SP a data pointer. Interrupt entry there can overwrite data. No exact first corrupting instruction was traced. The successful revision saves the previous interrupt state via LD A,I, masks the 128-byte transfer and restores the state after restoring SP. Do not infer NMI safety or silicon qualification of the LD A,I boundary. RC uses LDIR with a normal stack and needed no extra mask.

The longer trials sampled low mappings and SP at each refusal. cpmsim saw system and storage banks. RC saw pages 50 and 60 and expanded data pages above 255. SP remained in AF00h–AFFFh at those samples. Samples demonstrate execution under different mappings, without proving every instruction boundary.

## Limits and next decision

The timer is the earlier synthetic 100 Hz stimulus. cpmsim polls its PTY from the injected timer handler. RC receives ACIA interrupts through the test vector. Neither platform ran a production interrupt chain. The ROM hash check remained in force. No hardware, live secondary UART, flow control, continuous stream, transmit path, real clock, concurrent mutator, arbitrary client, NMI or abnormal exit qualification. The interrupt code drains until empty and its one-byte queue index can wrap on longer streams. The client checks and consumes its own test bytes. Production must preserve pending input for its intended recipient, bound queue use, restore firmware interrupt state and guarantee cleanup. Timer service and real console delivery are separate integration questions.

## Reproduction

Use a fresh disposable tools/studies tree and the [previous environment](../mmspause/README.md) with assertions enabled. The first build supplies the baseline instrumented emulator. The second adds stack and mapping samples plus the longer burst. Parent marker intervals 225 and 227 combine multiple calls. Use the inner events for timings.

~~~sh
set -e
bash mmspause/make.sh pausebin4
bash mmsirq/test.sh cp single b
bash mmsirq/test.sh rc single a
bash mmsirq/stress.sh
bash mmsirq/test.sh cp single stress
bash mmsirq/test.sh rc single stress
python3 mmsirq/check.py b a
~~~

[Checked results](results.txt) use T-states. Trials 0 and 1 are controls, 2 and 3 cover 1,024 objects and 4 and 5 cover 4,590. Even trials inject one character. The standard runs b and a use a 16-character burst. Stress repeats A through P eight times in trials 3 and 5. Zero SP in unsampled rows indicates no instrumentation. Marker 191 means refusal, 192 unexpected admission.
