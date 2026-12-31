# Banked 1.5.1 study — retiring the live command reader

**Recommendation.** Withdraw the live `CCP name` interface in 1.5.1 with a compatibility notice. Preserve the built-in input path, CPX extensions and offline CCP installation. Leave the 1.5 tag and archives intact. This study changes no production code and makes no release decision.

## How the requirement changed

Dates and times below use Taipei time. The recorded decisions distinguish the owner's objective from the implementer's choice.

| When | Evidence | Significance |
|---|---|---|
| 18 December | [EDR-0082](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-0082), [0083](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-0083) and [0084](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-0084) | The OS keeps definitions. A different processor can choose its own interpretation and routines. |
| 28 December | [EDR-1134](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1134) and [offline study](2026-12-28-current-ccp.md) | Qualification of complete default and Mini BCP1 images across boot profiles. This Mini starts at boot. It cannot demonstrate preservation of a running session. |
| 30 December, 20:53 | [Owner direction](https://github.com/CPMArchives/BetterCPM-Banked/commit/b06417e7e21fb1f06ed250f36d8383dabdbcd694), EDR-1155 | Combine relocation, dynamic CPX and replaceable CCPs sharing the environment. Permission to split the processor concerns placement. |
| 30 December, 21:26:59 | [First implementation](https://github.com/CPMArchives/BetterCPM-Banked/commit/6b53103f19bb106c2811a078769f74546928c910), [EDR-1157](https://github.com/CPMArchives/BetterCPM/blob/b3b38866fa1f3dc26eff01507736b6cc2670b152/docs/engineering/decisions/accepted/EDR-1157.md) | The implementer introduced the one-record reader, the selector and the demonstration together. The decision explicitly classifies this as an experimental trial. |
| 30 December, 21:57–22:21 | [Operator guide](https://github.com/CPMArchives/BetterCPM-Banked/commit/9b9e5d4f10d6f42f83812c24f75ce78eef0fc739), [programmer interface](https://github.com/CPMArchives/BetterCPM-Banked/commit/fb3f79beb0475ecf4abc03ce0fb331a5e484fa54), [assurance handoff](2026-12-30-ccp-assurance.md) | The trial became the documented and tested replacement boundary within PR 130. The handoff discloses that only command acquisition changes. |
| 31 December, 12:56–13:04 | [PR 130](https://github.com/CPMArchives/BetterCPM-Banked/pull/130) merged, then [release preparation](https://github.com/CPMArchives/BetterCPM-Banked/commit/1b86a4852cbba45cc4c9a045b1fa6590cafe89f2) | [Release notes](../releases/BANKED-1.5.md) explicitly describe the reader as supported. [Packaging](../../packaging/banked-1.5/pack.py) supplies user and programming instructions and SDK source. |

The recorded rationale was to retain bindings and avoid serializing mutable state. An offline switch restarts the system. A transient shell competes for application memory. The trial sidestepped both by retaining the existing processor. [MINI](../../tools/ccp15/mini.mac) calls the same built-in reader and rewrites a leading SHOW followed by a space to ECHO. The original processor still interprets and executes the result. An extension could supply that verb. An arbitrary reader can also transform input before normal processing.

No separate approval was found making that trial the definition of full replacement. The release was authorized. The distinction was disclosed, but the broader requirement remains open. [EDR-1167](https://cpmarchives.github.io/BetterCPM/decisions.html#EDR-1167) assigns long-term replacement to the 1.6 investigation. A future demonstration should exchange the actual interpreter and show that the OS-held definitions remain usable by the second interpreter and after a failed switch.

## Measured resident cost

All addresses are hexadecimal, endpoints inclusive. All eight profiles produced the same Bank 0 sizes. The [linker](../../tools/ccp15/integrate.py) writes a fixed-size CCP slot. Counts below describe reassignable space inside it.

| Bank 0 region | Reservation | Contents | Unused within reservation |
|---|---:|---:|---:|
| 2493–2565 | 211 | 151 installer | 60 |
| 288A–2989 | 256 | 218 selector, messages, FCB, flag and input gate | 38 |
| 298A–2A09 | 128 | 128 live reader | 0 |
| 2A0A–2A89 | 128 | 128 staging | 0 |
| 2A8A–2AB2 | 41 | 0 | 41 |
| **Total** | **764** | **625** | **139** |

The two reusable spans are 211 and 553 bytes. Both records are reserved even with DEFAULT selected. The stage is required only during installation but cannot be reassigned safely under the published layout. Removing the interface brings the Bank 0 memory checker from 197 to 961 bytes, with two extra four-byte range descriptors in existing checker slack (69 to 77 bytes). The proposed checker deliberately writes the recovered ranges. Remove their descriptors before assigning another owner.

In Bank 2 the direct read target replaces an equal-length call. Removing the selector service and conditional branch shortens the loop by ten bytes on each machine, from 242 to 232 on cpmsim and 254 to 244 on RomWBW. These bytes are separate from Bank 0. No extra TPA, MMS capacity, RSX admissions or physical banks result. The disk file occupies one 128-byte record, one 4 KiB allocation block on the composed test disks, and a directory entry. Removing the file alone recovers no resident memory.

## Removal and compatibility

1. Remove the reader installer, selector, live and staging reservations and both dispatch substitutions. Preserve the call at 1EB0h, both stack handlers at 4D00h, CPX state and exchange. Disabling BCPM_DIRECT wholesale would also remove required services.
2. Stop injecting MINI.CCP. Preserve the earlier [offline Mini](../../src/banked/mini.mac) and BCP1 tools. Keep the live example only as a historical test input. Update the operator guide, SDK reader example, programmer reference, release notes, package assembly and current media. Preserve archived evidence.
3. The selector accepted any permitted A0 stem with the right header and checksum. Existing scripts using CCP DEFAULT, CCP MINI, third-party readers or SHOW need migration. Remove switch lines and use ECHO for the sample verb. Other readers need individual review. Normal command resolution resumes, so a user-installed CCP command could run. Hiding documentation would leave that contract and the loader in place.
4. Rebuild matched Bank 0 and Bank 2 images, both backup segments and selector media. The host checks the segment CRC. Replacing one file on a released installation is unsafe. Refresh the qualified image manifest after testing, then regenerate all affected packages, checksums and live media. Update reader-dependent fixtures while retaining the surrounding session, rollback and integration assertions.

## Experimental evidence and limits

[Reproduction scripts](../../study/ccp151/) create private copies of the 1.5 build tools. The [audit and transcripts](evidence/2026-12-31-ccp151-reader.json) list control then trial SHA-256 values for each composed image. The 20 control inputs matched the corrected 1.5 manifest. All 20 trial directories lost only MINI.CCP and both Bank 0 spans contained the expected check patterns. These comparisons concern the inputs before final package stamping.

All eight single-profile probes and both base selector boots passed. The single-profile probes use disposable drivers.img copies and deliberately put a valid MINI.CCP back beside an invalid file. Check the negative commands, prompt, environment, aliases, import/export, both stacks, history, maximum and oversized COM behavior, CPX state, seven RSX admissions, eighth refusal and three alternating B2STAT results. The separate RomWBW selector probes use the base paired complete images with automatic 63K and manual 62K. These are focused development tests. They do not establish full driver, timing, nested-shell, recovery, offline installation or release-package qualification.

To reproduce, use the input kit and emulator labs from the [1.5 qualification](2026-12-30-ccp15-requalification.md). Use new absolute paths for BUILD and OUT. The run here reused the existing matching profiles and ran some boots concurrently.

~~~sh
unset BCPM_TRANSFER BCPM_CCP15_FAST
bash tools/ccp15/build.sh "$KIT" "$BUILD"
bash study/ccp151/run.sh "$BUILD/profiles" "$PLATFORM_LAB" "$RAW_KEY_LAB" "$OUT"
~~~

For production, repeat the affected 1.5 regressions and timing observations on the final matched build. Request independent review of the changed boundaries and packages. No merge, publication or final disposition follows from this study.

[Unnumbered decision proposal](decisions/pending/2026-12-31-ccp151-reader-retirement.md)
