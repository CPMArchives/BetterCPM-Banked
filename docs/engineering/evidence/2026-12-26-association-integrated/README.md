# Banked 1.3 integration review for nested shells and file associations

26 December 2026. Optional build on merged 1.2 source 96c059f2f10936ad8a9c571bca3c583cd65b4bdc. The build retains the baseline version identification. Repeat qualification with the final version and packaged release media before publication.

## Intake and disposition

- [PR 66](https://github.com/CPMArchives/BetterCPM-Banked/pull/66) at a2c1f93fc48adc7b3fb37918d25c7e7b33945dfb supplies the three-level shell and helper recovery.
- [PR 70](https://github.com/CPMArchives/BetterCPM-Banked/pull/70) at fab2c4694faec1948e58d0a498aca69151954084 adds CONFIG associations, ECP session accounting and queue observation. The combined proposal takes both changes once. Preserve the merged console and release media handling.
- [PR 65](https://github.com/CPMArchives/BetterCPM-Banked/pull/65) at c8db1d0a776547ee71efabacf5c8d7f22cdc126b supplies experimental evidence. Its queue observer matches the integrated source byte for byte. Keep the four-level prototype separate. Refer the [study candidates](https://github.com/CPMArchives/BetterCPM-Banked/tree/c8db1d0a776547ee71efabacf5c8d7f22cdc126b/docs/engineering/decisions/pending) on native handoff, session frames and credit, queue writes and media recovery for central reconciliation with the [association candidate](../../decisions/pending/2026-12-26-association-ecp-session.md).

## Integration corrections

The console change invalidated the CCP patch context and the old prompt synchronization. After updating both, the linker rejected the original decoder location. The system extends through 0506h in the largest measured case. The [placement candidate](../../decisions/pending/2026-12-26-association-decoder-placement.md) moves the decoder and its caller to use 0508h–052Fh. The verifier checks bounds and the linked call. The original handoff describes the earlier layout.

The cpmsim fixture now builds the secondary disk directly from the FDF map. This removes a redundant LibDsk write that failed on Linux before the image would have been replaced. All 14 cpmsim secondary images matched the prior working setup byte for byte. Both main cpmsim scenarios passed again with the revised staging.

## Emulator results

| Platform | TPA bytes | Fixed MMS bytes | Main commands | Write fault runs | Packaged boot and session |
|---|---:|---:|---:|---:|---|
| cpmsim 63K | 64512 | 512 | 48 | 6 | Both passed |
| cpmsim 62K | 63488 | Disabled | 46 | 6 | Both passed |
| RomWBW 63K | 64512 | 506 | 49 | 1 | Both passed |
| RomWBW 62K | 63488 | Disabled | 44 | 1 | Both passed |

[Profiles](profiles.json) and [media hashes](media.json) record the integrated results. Three builds per profile produced identical test disks. The common memory and fixed MMS bytes matched shell controls. Each packaged session produced three expected SH IO diagnostics during injected interruptions and completed recovery. Extended shell and helper fault tests passed on cpmsim at both sizes.

Follow the [reproduction procedure](../../../../profiles/associations/README.md) on disposable media. RomWBW activation can overwrite MD0. Keep DRI SUBMIT and raw test fixtures private. Ship matching boot tracks, shell, CONFIG, HELP and A0:ECP.COM together if this profile is selected.

The tests cover sequential shells. Hardware, concurrent switching, raw sector modifications outside the adapter, torn writes and repeated failures remain outside the evidence. A substitute handler exercised ZEX precedence. A same-name replacement can change the executable selected by name.
