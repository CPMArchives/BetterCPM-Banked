# BetterCP/M Banked 1.3 release qualification

27 December 2026, Taiwan. Engineering Assurance qualified the candidate on disposable emulator disks. Publication and tagging require separate authorization. The preserved 1.2 baseline is 96c059f2. [Integration source](https://github.com/CPMArchives/BetterCPM-Banked/commit/a0ad4c110793033cc7e3c682310fd115a0cedda6) produced the system code. The follow-up changes cover test instrumentation, evidence and register reconciliation.

## Results

| Emulator | Active TPA | Fixed MMS | Association commands | Queue write faults |
|---|---:|---:|---:|---:|
| cpmsim | 64,512 | 512 | 48 | 6 |
| cpmsim | 63,488 | Off | 46 | 6 |
| RC2014 RomWBW | 64,512 | 506 of 512 | 49 | 1 |
| RC2014 RomWBW | 63,488 | Off | 44 | 1 |

The [component maps and hashes](profiles.json) cover four main runs and 14 write interruptions. The [packaged checks](checks.json) identify disk and trace hashes. Both RomWBW layouts boot from one dual-layout image per edition. The private test disks include additional commands. The packaged tests start with the shipping images.

- Both platforms passed 62K BASIC fallback, ordinary 63K session tests and 63K MMS tests. The two combined sessions used MONITOR DEC with active MMS, CONFIG associations, nested launch and return, equal-length SUBMIT replacement, cancellation, retry, execution budgets and a full-size program. Each handled three expected SH IO messages, retained DEC, returned to BASIC and recovered its free pool of 122,240 or 244,992 bytes.
- All [29 MMS cases](mms.txt) and 16 deployment scenarios passed. The latter exercised the SDK client, ordinary builds, missing or invalid components and recovery. The cpmsim extended shell and damaged helper checks passed at both sizes.
- [Screen replay](screens.txt) checked 1,920 cells, clipping, attributes and cursor restoration across ANSI, DEC and VT52. The 62K fallback kept BASIC.
- Fresh installation and upgrade from the published 1.1 slices passed on HD512 and HD1K with both the 62K ordinary host and 63K MMS host. Tests compared adjacent volumes, boot areas, expected files and protected upgrade data. The source host for each run was the corresponding 1.3 package.
- The Linux launcher built the packaged emulator and passed ordinary 62K, ordinary 63K and MMS startup checks. Both builds produced the same six [archive hashes](../../../releases/BANKED-1.3.sha256) after refreshing the SDK guide. All member hashes and archive CRCs passed. The final documentation adjustment touched only TCAP links and the SDK shell guide.

## Faults found and resolved

The path bridge grew from 164 to 253 bytes with TCAP. The original queue code occupied the same region. The old 0508h decoder placement also conflicts with the combined system. RomWBW now uses the entire 0100h–053Fh slot. The 512-byte loader uses two local relative branches. Keep all linker bounds enforced.

The first replacement location crossed the MMS dispatch and warm stub installed at runtime. The cpmsim build repeated its prompt after activation. The final production layout avoids the live dispatch and both warm stubs. A separate test-only fault injector subsequently collided with the longer RomWBW stub. It now uses two checked gaps at 5F34h and 5FF3h on disposable copies and restores the original BIOS WRITE vector after one failure. All 14 fault cases were repeated with this injector.

## Reproduction

Use the checked 1.0.3 input kit, stock RCZ80_std firmware, published 1.1 cpmsim source ZIP and a private copy of the original DRI SUBMIT. Set ECP_PLATFORM as described in the [association guide](../../../../profiles/associations/README.md). Use fresh paths for each output.

```sh
python3 -B tools/build_banked_13.py "$KIT" "$MEDIA" "$ROM"
python3 -B tools/package_banked_13.py "$RUNTIME" "$MEDIA" "$ARCHIVES"
python3 -B tools/check_banked_candidate.py "$ARCHIVES"
python3 -B tools/assoc13/qualify.py "$KIT" "$DRI_SUBMIT" "$WORK" --tcap
for platform in cpmsim romwbw; do
    python3 -B tools/assoc13/media.py "$MEDIA/enabled" "$WORK/dec-$platform" "$platform" 63 --display --session --dri "$DRI_SUBMIT"
done
```

Use the TCAP screens and replay tests with the enabled images and the separate 62K directory. Use test_mms_integration.py with the Phase D case list against the enabled images, and the Phase F client with both directories. RomWBW activation can destroy MD0 data. Keep test fixtures and traces private.

## Decision review and limitations

[Central review PR 840](https://github.com/CPMArchives/BetterCPM/pull/840) admitted the following records. EDR-1119 supersedes the trial placement in EDR-1111. The five ECP studies in PR 65 remain supporting material on their study branch. Historical registration does not confer independent assessment.

| Source candidate | Permanent record |
|---|---|
| [warm-iobyte](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-warm-iobyte.md) | [EDR-1103](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1103) |
| [journal-mms-console](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-journal-mms-console.md) | [EDR-1104](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1104) |
| [shell-recovery](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-shell-recovery.md) | [EDR-1105](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1105) |
| [shell-owner](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-shell-owner.md) | [EDR-1106](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1106) |
| [shell-session](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-shell-session.md) | [EDR-1107](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1107) |
| [shell-production](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-shell-production.md) | [EDR-1108](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1108) |
| [shell-helper-recovery](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-shell-helper-recovery.md) | [EDR-1109](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1109) |
| [association-ecp-session](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-association-ecp-session.md) | [EDR-1110](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1110) |
| [association-decoder-placement](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-association-decoder-placement.md) | [EDR-1111](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1111) |
| [tcap-ownership-and-installation](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-tcap-ownership-and-installation.md) | [EDR-1112](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1112) |
| [tcap-private-ansi-slot](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-tcap-private-ansi-slot.md) | [EDR-1113](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1113) |
| [tcap-monitor-profile](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-tcap-monitor-profile.md) | [EDR-1114](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1114) |
| [tcap-cooperative-regions](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-tcap-cooperative-regions.md) | [EDR-1115](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1115) |
| [tcap-desk](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-tcap-desk.md) | [EDR-1116](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1116) |
| [tcap-dec-borders](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-tcap-dec-borders.md) | [EDR-1117](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1117) |
| [tcap-zsystem-survey](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-tcap-zsystem-survey.md) | [EDR-1118](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1118) |
| [banked-13-profile-integration](https://github.com/CPMArchives/BetterCPM-Banked/blob/a0ad4c110793033cc7e3c682310fd115a0cedda6/docs/engineering/decisions/pending/2026-12-26-banked-13-profile-integration.md) | [EDR-1119](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1119) |

Physical hardware, physical terminal variants, macOS launcher behavior, four-level shells, concurrent task switching, real ZEX execution, torn writes and out-of-band sector edits are outside this evidence. The launcher inherits the earlier macOS PTY caveat. RomWBW MMS remains for disposable emulated media. No website demo disk, release, tag or user disk was changed.
