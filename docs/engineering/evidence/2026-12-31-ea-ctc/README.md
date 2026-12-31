# Engineering Assurance → Coordinator and Dynamic CCP | Banked 1.5 CTC

31 December 2026 · [PR 130](https://github.com/CPMArchives/BetterCPM-Banked/pull/130) at 32288b6fc14ae17dfbce1640c4e9b1d582e2bf6d

**Bounded CTCH service passes. Sustained periodic deadlines fail on both builds in emulation.** Retain the corrected split. No differential CCP defect was demonstrated. Keep production merger and publication on hold. The prior functional and dispatch results stand. The separate 9,600-baud loss remains open for release disposition.

## Independent comparison

The follow-up changes documents, evidence and test tools only relative to 75e93449. I reproduced the supplied results.json byte for byte and independently reconstructed the event timelines. I ran three new pairs on disposable ordinary RomWBW 63K media, using the release 1.4.1 and corrected driver image hashes and unchanged RCZ80_std 3.6.0 ROM specified in the [handoff](https://github.com/CPMArchives/BetterCPM-Banked/blob/32288b6fc14ae17dfbce1640c4e9b1d582e2bf6d/docs/engineering/2026-12-31-ccp15-ctc.md). All six boots passed 700/700 stock calls and 2,100 verified callbacks each. All restored RCP, unloaded CTCH, executed resident DIR and returned to the prompt. No BAD INT occurred.

The sustained test uses a diagnostic CPX, separate from the bounded stock service. Count a callback as timely only if it returns before the next observed expiry. Each cell shows timely callbacks out of the first 2,048 expiries. Coalesced or cleared requests earn no credit.

| Emulator run | 1.4.1 ~100 Hz | 1.5 ~100 Hz | 1.4.1 ~497 Hz | 1.5 ~497 Hz |
|---|---:|---:|---:|---:|
| Supplied replay | 328 | 320 | 14 | 13 |
| Fresh pinned schedule | 354 | 354 | 20 | 9 |
| Same schedule with clear tracking | 374 | 328 | 13 | 24 |
| Earlier host poll, diagnostic only | 2,004 | 2,009 | 1,872 | 1,910 |

The relative ordering changes across runs. Console pacing affects exposure. These runs do not establish equivalence or a sustained advantage.

## Attribution

Across the complete fresh corrected run at divider 144, 3,005 of 3,041 late completions had reached the next expiry before CPU presentation. At divider 29 the figure was 4,405 of 4,421. These fractions exclude coalesced and cleared requests. The control showed 2,935 of 2,977 and 4,316 of 4,321. The diagnostic ISR took 91 T-states from entry through return. Every entered callback acknowledged the device, advanced the counter modulo 256 and restored PC and SP.

EmulatorKit b145b9003d94af73f92cca7f73c0ab1c6be6951d normally polls after 40 blocks of 3,650 nominal clocks, with earlier opportunities via recalculation and RETI. On a private host copy I added a poll immediately after CTC advancement when channel 3 was pending and no interrupt was live. No guest or ROM change. The corrected median expiry-to-presentation interval fell from 105,737 and 148,617 T-states to zero in the observer's block-based clock. This isolates a substantial host scheduling effect. It does not establish instantaneous delivery on hardware.

Even with the earlier poll the corrected build reached 279,203 and 285,095 T-states from presentation to entry. Those intervals include console and firmware activity. The control reached 284,724 and 284,756. Periodic deadlines still failed. For the stock driver the corrected reference run had 2,099 late completions and one timely completion. With the earlier poll both builds had 1,400 timely and 700 final completions with no following expiry to score.

## Unmatched clears

The host's have_im2 configuration flag is separate from the guest CPU interrupt mode. In the monitored reference pair all 63 control and 55 corrected unmatched clears occurred with that flag off, last accepted vector 78h and RETI observed at FF89h. EmulatorKit rc2014.c reti_event invokes ctc_reti for all four channels in that configuration. This accounts for pending CTC3 events being cleared without a CTC3 ISR. The earlier-poll pair still showed 59 and 58 such clears. Do not credit these as callbacks. Shutdown cancellation varies by phase, including zero pending requests on some stops.

## Recommendation

Close the focused review of bounded service. Keep sustained service explicitly unqualified. If a periodic deadline is required for release, validate against physical hardware or a timer model independently calibrated for interrupt presentation and acknowledgment. Do not adopt the diagnostic poll as a production fix. No 1.6 or unrelated operating-system work is required by this finding.

## Replay guide

Follow the handoff to build timerobs in a private USB build tree. Run variant.py there after build.py. Use the same run.py and check.py for timerobs, audit and quick. The independent.py script takes the resulting directories with sibling command logs. The first and second files report divider, expiries, merges, other clears, canceled requests, completions, then four counts in brackets for timely, already late at presentation, late after presentation and unscored. The final pairs are median and maximum T-states for expiry to presentation, presentation to entry, entry to completion and expiry to completion. CTCH first counts span multiple short calls and are not the sustained test. The extra file records clear timestamp, host wiring flag, most recently accepted vector, interrupted PC, RETI PC and live source. The earlier poll changes the host schedule only for sensitivity analysis.
