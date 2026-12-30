# Integrated loadable drivers on Banked

The staged BASIC profile combines registration, logical routes, unload guards, LIST, readiness and operator recovery in one linked system per configuration. The same system disk hash appears in all four runs for that configuration. The core and recovery boots also have identical populated media. Pending and clock boots add probes and packages before starting the emulator. Production sources, user disks and ROM are unchanged.

| Emulator | Maximum COM | MMS resident | Free at initial and final STAT MEM in core | Test transcripts |
|---|---:|---:|---:|---|
| cpmsim 63K | 64,512 | 512/512 | 122,240 | [Core](evidence/cpmsim-mms-core.txt) · [Recovery](evidence/cpmsim-mms-recovery.txt) · [Pending](evidence/cpmsim-mms-pending.txt) · [Clock](evidence/cpmsim-mms-clock.txt) |
| cpmsim 62K | 63,488 | absent | — | [Core](evidence/cpmsim-62-core.txt) · [Recovery](evidence/cpmsim-62-recovery.txt) · [Pending](evidence/cpmsim-62-pending.txt) · [Clock](evidence/cpmsim-62-clock.txt) |
| RomWBW 63K | 64,512 | 506/512 | 244,992 | [Core](evidence/romwbw-mms-core.txt) · [Recovery](evidence/romwbw-mms-recovery.txt) · [Pending](evidence/romwbw-mms-pending.txt) · [Clock](evidence/romwbw-mms-clock.txt) |
| RomWBW 62K | 63,488 | absent | — | [Core](evidence/romwbw-62-core.txt) · [Recovery](evidence/romwbw-62-recovery.txt) · [Pending](evidence/romwbw-62-pending.txt) · [Clock](evidence/romwbw-62-clock.txt) |

## What the tests establish

The linker stages [the reference tree](https://github.com/CPMArchives/BetterCPM-Banked/commit/e18bb1902c243f3b94483d509bf83ce69d16191f) with the earlier study modules. Each boot compares common, bridge, system, fixed MMS and RSX metadata with the matching reference. Both 63K builds also compare the fixed kernel and its padding byte for byte. The 62K fallback boots separately. The driver support occupies existing banked space. The tests do not exercise automatic fallback selection.

The core run rejects a failed initializer, an invalid mask, a bad descriptor version and a conflicting controller. RTC, SIO and CTC then coexist. A selected clock, assigned printer and active counter each block removal. A standard function 182 client exercises seconds rollover and a pulse-driven counter. BIOS LIST and BDOS function 5 reach one channel. Original DRI PIP reaches the other. Switching back verifies independent counters and data. The maximum COM runs before loading, with all three present and after removal. Original DUMP and DDT display known data. The runner checks ED output, ASM object bytes, the PIP copy and all five COM binaries on the resulting disk.

By default BIOS input and output bypass framing. In the managed tests a bell signals an operator request. The test adapter displays the instruction and supplies R or S over a separate socket, multiplexed onto the console. No hotkey is reserved on a plain terminal. With eight guest bytes queued and 192 held at the host, Retry reaches another request and Skip allows the program to read all 200 in order. In one interactive PIP session Skip suppresses further LIST output while a file copy succeeds. Explicit resume and retry deliver Z once. A return to the CCP also clears suppression.

Skip cannot retract an accepted byte. The pending run verifies one acceptance and one attempt after Skip, refuses unbinding and unloading, then polls the original transfer to completion before issuing a second write. The totals end at two acceptances and two attempts. A pending provider that never completes still needs recovery. The emulator tests cover cooperative polling, not a stalled firmware call, disconnected console, direct application port access or an interrupt-driven driver.

## Platform boundary

The SIO test implements two virtual transmit channels. On cpmsim a second provider sends Aa and Z to the distinct printer and auxiliary output files through ports 3 and 5. The CTC test advances on explicit pulses. These results leave Z80 SIO register programming, CTC interrupts, interrupt sharing and physical hardware unqualified.

The live clock provider samples BCD seconds twice through cpmsim rtc80 ports 25/26 or RomWBW HBIOS GETTIM. The harness checks the host time interval across rollover. The descriptor uses the study's logical RTC resource row. It does not establish a universal hardware decode. Only seconds were compared.

On RomWBW 63K, calling GETTIM on the ordinary leaf stack closed the guest console. Restoring the service mapping alone also failed. The working provider saves SP in IX, switches to the common F800h stack used by FIRM, calls the firmware, restores the page 63 overlay and returns to the leaf stack. The comparison implicates stack visibility during the firmware mapping change. It does not establish the exact failing instruction. The provider rejects placement of its executing code in the remapped window. This workaround is specific to the tested RCZ80_std layout. A general firmware gateway and other layouts require separate validation.

## Reproduction

Use a fresh checkout with the input kit, reference builds and DRIVER_LAB from [the original study](../drivers/README.md). Use disposable media and an empty emulated MD0. Run these commands from study/integrated with assertions enabled.

```sh
bash build.sh
bash test.sh fresh
```

Use a fresh tag for every rerun. Each generated session has independent media and emulator state. The runner checks the full console in memory and keeps local raw transcripts under runs. The tracked logs contain command responses, with longer replies shortened. Recheck the saved results with `python3 -B verify.py evidence`.
