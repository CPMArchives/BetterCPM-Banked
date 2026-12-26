# MMS Phase F implementation and emulator qualification

26 December 2026 · BetterCP/M Banked 1.1 optional 63K profile · main e128d896 plus the [assessment](MMS-PHASE-F.md) and Phase F changes

**The original startup failure is resolved on both emulators.** Ordinary images remain available. The enabled profile adds live [CONFIG and STAT reporting](../user/MMS.md), checked startup commands and a [caller-linked SDK](../../sdk/banked/mms/README.md). RC activation still requires an explicit operator command on disposable media. No ROM change, persistent takeover, new BDOS selector or saved-drive format change was introduced.

## Footprint and accounting

| Bytes | cpmsim | RCZ80_std 3.6.0 |
|---|---:|---:|
| Fixed MMS including scratch | 512 | 506 |
| Fixed slot | 512 | 512 |
| Usable TPA | 64,512 | 64,512 |
| CONFIG.COM | 15,616 | 16,128 |
| STAT.COM including both RC layouts where applicable | 11,392 | 22,784 |
| Managed | 131,072 | 253,952 |
| Initially free | 122,240 | 244,992 |
| Initial MAXALLOC | 121,984 | 244,736 |
| Free under test load | 19,200 | 141,952 |
| Free after teardown | 122,240 | 244,992 |

COM sizes include 128-byte record padding. The probe independently reassembled and compared the fixed slot and ran BIG through FCFFh. Existing switcher, pool and banked costs follow the [integration budget](../../src/banked/mms/README.md). The cold reader temporarily occupies two 127-byte CCP buffers before normal command input. Its code retires before the first dispatch. The 40-byte early area remains available to the warm path. Reporting uses transient A000h request storage and, only on detail requests, the A100h–A6FFh owner table.

The early guard reads at most 64 records and accepts 1–63 with a matching role tag and CRC16. Files are read again for execution. This assumes stable, trusted boot media. An invalid command leaves the normal startup path usable. Successful boot alone cannot establish MD0 ownership. The builder reads back A0 system commands against the assembly and emits padded file hashes for checking installations. A valid older file with the same tag must still be checked against its manifest.

## Evidence

- [29/29 integration cases](../../src/banked/mms/phase-f-results.txt) covered limited memory, startup suppression, owner and grant lifetimes, interrupted RC activation and recovery, occupied and assigned MD0 refusal, 62K fallback, XSUB, FDF, NDR and RSX paths. An earlier campaign exhausted host storage on seven copies. They passed on retry. The final clean rebuild ran all 29 successfully.
- [16/16 deployment cases](../../tools/studies/mmsphasef/deployment.txt) covered ordinary and enabled profiles plus absent, truncated, substituted, bit-damaged, zero-length and oversized early commands on each emulator. Every damaged copy reported the file once, completed startup, refused discovery and executed BIG. The active cases were repeated with paging to completion and an early Q exit.
- Both live runs reported 102,528 charged bytes for a 102,401-byte object, 256 bytes for a 129-byte reservation and exactly one charged owner row. The guest linked the production STAT formatter to observe the charge before warm cleanup. The separate STAT command verified the idle case. A low request produced ADDRESS. An eight-byte payload crossed object offset 65535.
- Native HI-TECH C 3.09 compiled the test and example on cpmsim. The same executables and z80asm MAP example passed on both systems. The C test exercised all 15 selectors, including DENIED without a TRANSFER grant. The private high.mac test exercises a successful authorized transfer. The compiler front end failed to chain through $EXEC, so the reproducible build runs its passes separately.
- Additional checks passed for 63K → 62K → 63K with saved CONFIG sectors and CRCs, linear RAM256 and read-only 512 MiB storage, cpmsim media relogin after functions 13 and 37 and packed XSUB cancellation. A subsequent package build reproduced both enabled images and both command manifests byte for byte. Extracting the SDK and rebuilding map.com reproduced the tested binary.
- Physical hardware, other firmware, arbitrary third-party compilers and independent assurance remain unverified. The SDK tests cover ordinary application use and a high visitor. The ROM and native compiler are external inputs. This is an implementation report, not a release authorization.

## Reproduction

Use the [Phase E setup](../../src/banked/mms/README.md), pexpect, a fresh output root and [HI-TECH C for CP/M](https://github.com/agn453/HI-TECH-Z80-C) unpacked to lowercase files. The compiler archive used was htc-bin.lbr, Git blob 3774fc45ce7e1e8ae1b3fc25137d77225abde6e8. CPMSIM and RC2014 identify the simulator executables. Use an absolute CPMSIM path for the temporary symlink.

```sh
python3 tools/build_banked_tpa.py "$KIT103" plain --linear --rom "$ROM"
python3 tools/build_banked_tpa.py "$KIT103" enabled --linear --rom "$ROM" --mms
python3 tools/qualify_mms_phase_d.py "$KIT103" "$CPMSIM" "$RC2014" "$ROM" regression --jobs 4
python3 tools/studies/mmsphasef/compile_sdk.py "$HTC" "$CPMSIM" enabled/disks/drivea.dsk sdk-test
MMS_SDK=sdk-test python3 tools/studies/mmsphasef/run.py plain enabled "$CPMSIM" "$RC2014" "$ROM" deployment
python3 tools/check_mms_layouts.py "$RC2014" "$ROM" enabled/Banked-USB.ide
ln -s "$CPMSIM" enabled/cpmsim
python3 tools/check_banked_tpa.py enabled --only linear
python3 tools/test_media_relogin.py "$CPMSIM" enabled/disks/drivea.dsk --banked
python3 tools/build_batch.py --assembler "$(command -v z80asm)"
python3 tools/test_xsub_cancellation.py "$CPMSIM" enabled/disks/drivea.dsk build/utilities/XSUB.COM --packed
```

The deployment log starts with SHA-256 values for plain drive and IDE, enabled drive and IDE, ROM, example.com, sdkcheck.com and map.com in that order. The active tuples give objects, managed, free, metadata, pinned, reserved and payload before use, under load and after FREEALL, followed by idle MAXALLOC and the owner row. The original six-case evidence in results.txt belongs to the pre-fix assessment. See the candidate records for [deployment](decisions/pending/2026-12-26-mms-phase-f-implementation.md), [startup](decisions/pending/2026-12-26-mms-cold-guard.md) and [native bindings](decisions/pending/2026-12-26-mms-native-sdk.md).
