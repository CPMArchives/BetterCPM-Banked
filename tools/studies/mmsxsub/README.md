# Restoring XSUB beside the integrated MMS

26 December 2026. Isolated BetterCP/M Banked 1.1 63K studies. [Run output](results.txt) · [Parent integration](../mmsintegrate/README.md).

The old Bank 0 handler occupies 510 bytes. Reassembling at 5600h with the A-drive queue binding first had to reproduce the released bytes exactly. The test reassembles at 0C00h and changes the three existing references to XS_MANAGER (0C00h), XS_ZERO (0C4Eh) and XS_LINE (0C5Eh). The image occupies 0C00h–0DFDh, leaving two bytes. The private MMS slot remains 5600h–57FFh, including the now unused seven-byte unsupported response. There is no new public call, switcher code or installation command. The test preserves ASK.COM and ASK.SUB by copying them to unused directory and disk blocks before the MMS harness repurposes their original slots.

Both expanded profiles passed four SUBMIT ASK runs each. Each cycle runs the script after MMS installation and BIG, then repeats it after the mixed workload, two controlled exits, reporting, a second BIG probe and metadata exhaustion tests. COLD separates cycles. The client must read FROM BATCH and PRICE $5 through BDOS Function 10, including dollar-sign handling, finish and return to the prompt without typed answers. Both applications and XSUB.COM come from the released media. The two platforms passed eight BIG probes combined. Only the single mixed workload was repeated here, excluding the separate 19-case MAXALLOC suite.

An apparent gap in the cold image at 3E00h is part of the CCP load area. Direct use there failed to reach a usable prompt. The 0E00h physical buffer and 0800h mapper are also unsafe. The early copy to 7000h collided with recovery. A later copy there failed during scripted input. Instrumenting cpmsim showed stack writes from 709Ah and session writes inside that region. Copying from 3E00h to 0C00h immediately before the CCP load worked, but direct placement in the core produced the same test results without a copy hook. The retained harness reproduces the direct placement.

**Compatibility limit.** The optional FDF service in tools/build_banked.py uses 0C00h–0DFFh on some profiles. The trial makes no provision for their simultaneous use. An empty slot on disk cannot guarantee exclusive runtime ownership. Confirm the active mapping and enforce it in the builder before adoption. Qualify alternate media, configuration changes, the full batch suite including keyboard fallback, abort and queue errors, and hardware separately. Do not deploy these disk patches.

Follow the parent instructions through building intbin, then run from a fresh tools/studies copy with the same environment.

~~~bash
bash mmsxsub/test.sh cp
bash mmsxsub/test.sh rc
~~~
