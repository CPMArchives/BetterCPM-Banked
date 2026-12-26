# MMS deployment assessment · BetterCP/M Banked

Historical assessment. See the [subsequent implementation and regression results](MMS-DEPLOYMENT.md).

26 December 2026 · main at f08b89b · cpmsim linear and RCZ80_std 3.6.0 in emulation

**Proceed with transient utility and SDK work. Keep the optional build and the RC experiment separate from ordinary distribution.** Existing public calls supplied every figure required for STAT in the workload tested. Both intact systems retained the full application area. Incomplete boot media exposed an unresolved failure on both targets. This study changes no shipping programs, ROMs, startup defaults or saved formats.

## What users would get

| Measurement in bytes | cpmsim | RomWBW |
|---|---:|---:|
| Fixed kernel in 512-byte slot | 512 | 506 |
| Application area, 0100h through FCFFh | 64,512 | 64,512 |
| Managed | 131,072 | 253,952 |
| Pinned services | 8,704 | 8,704 |
| Initial metadata | 128 | 256 |
| Initially free | 122,240 | 244,992 |
| Initial largest allocation | 121,984 | 244,736 |
| Free with test objects | 19,200 | 141,952 |
| Metadata with test objects | 384 | 512 |
| Free after FREEALL | 122,240 | 244,992 |

The runner assembled each fixed component and compared the entire padded slot with the disk. BIG executed before and after the active trial. The 512-byte limit covers the fixed component. The [integration budget](../../src/banked/mms/README.md) separately accounts for the existing 768-byte switcher, 40-byte startup slot, installers, banked tails and pool costs. No additional resident bytes were used by the probe. Future integrated utility sizes remain to be measured.

## Installation and recovery come first

Both ordinary images ran BIG and declined discovery. On the selected cpmsim image A0:MMSINIT ran before startup. On RC, A0:MRECOVER ran and discovery remained unavailable until an explicit claim. Previous [Phase E evidence](../../src/banked/mms/phase-e-results.txt) covers 29 cases including limited memory, startup script absence, COLD, claim interruption and 62K fallback. These are prior results, separate from the six Phase F cases.

Removing **MMSINIT.COM on cpmsim** or **MRECOVER.COM on RC** from otherwise enabled copies produced a lone question mark and a bare A0> prompt instead of the configured ROOT prompt. Neither returned the BIG success line within 20 seconds. Individual character echo also failed during investigation. This establishes a failed usability check. It does not establish a CPU hang, prove the state of MD0 or identify the cause. Missing STARTUP.SUB is a different case.

Before wider distribution, verify the matching user-zero files against a build manifest after packing and after upgrade. Reproduce missing, mismatched and truncated commands, trace CCP input and startup dispatch, then exercise a documented recovery path from known-good media. Require a useful diagnostic and a demonstrated usable fallback or controlled refusal. Never infer that it is safe to reassign MD0 after failed recovery. Adding a resident fallback would compete for a full fixed slot on cpmsim. Test packaging and the existing boot path first.

## CONFIG and RomWBW policy

| Condition | Observed behavior | Proposed presentation or action |
|---|---|---|
| Ordinary or unsupported layout | No active interface on ordinary images. Prior RC 62K trial refused activation. | Keep normal drive configuration. Show MMS unavailable when discovery fails. |
| cpmsim enabled, 16 banks | Automatic pool and RAM256 coexist. A file copied to M remained readable with identical text after the workload. | Show active pool separately. Retain automatic installation on this build. |
| RC before claim | M initially mapped to IDE0 slice 12. Unverified storage and assigned MD0 caused distinct refusals. | Report bindings. Never detach M automatically. |
| RC after claim | CONFIG /SET M RAM returned a generic incompatible-device message and M stayed unassigned. | Explain the conflict when the provider and live state are known. Keep other drive changes independent. |

Propose a read-only MMS section in CONFIG /SHOW first. Rediscover on every invocation. An edition signature identifies a candidate system. Only successful keyed discovery and INFO establish usable capacity. A failed probe alone cannot distinguish a missing command, a declined claim and an unsupported build. Keep the installer's precise error when available. Avoid writing runtime state to the existing saved assignment sectors. A persistent preference would require versioning, rollback and tests across 62K and 63K, including older CONFIG programs. No new CONFIG syntax is approved here.

For stock 512 KiB RC, keep **explicit, session-only use on disposable media**. Any later CONFIG action should invoke the existing claim procedure after a data-loss warning. Require the exact supported provider, initialized empty directory, detachment across every letter and verified exclusive ownership. Empty directories can still hide recoverable deleted data. Reuse can destroy it. The unmodified ROM's volatile driver range closes during the claim. The first 8 KiB of 256 KiB remain outside the pool to protect the directory. The remaining 248 KiB are gross. A split RAM disk has no demonstrated independent bounds here.

Recovery checks and fresh claim proofs remain separate. A warm application return keeps the pool. A cold recovery must never authorize automatic reuse from an old marker. Follow the [tested recovery rules](../../src/banked/mms/README.md) if closure was interrupted. Other firmware, power behavior and physical timing remain unverified. No board is required for the emulator assessment.

## STAT

The current RC STAT MEM map was identical before and after activation. The cpmsim map names the gateway. Neither display supplies live totals. Keep the map and append basic INFO per [Q9](decisions/pending/2026-12-26-mms-q9-closure.md). Display managed, pinned, metadata, reserved, payload and free bytes separately. Offer owner totals and MAXALLOC only on request. A new allocation needs metadata, so reporting free as the largest request would overstate both idle pools by 256 bytes. Report unavailable separately from zero free. Avoid double counting the mapped address space and managed pool.

The independent guest allocated 102,401 bytes and reserved 129. QUERY gave 102,528 charged payload bytes. The 1,536-byte owner report had one charged row with one allocation and one 256-byte reservation. Eight bytes written and read at offset FFFCh crossed the 64 KiB object boundary using low application buffers. Both ledgers balanced and MMSFREE independently confirmed the final value. This measures the reporting interface within a live client. An owner that has already exited may have been cleaned up before a separate STAT invocation.

Disk directory lengths in 128-byte records were unchanged between ordinary and enabled profiles. CONFIG occupied 119 and 122 records respectively, STAT 83 and 172. The RC dual STAT occupies 22,016 padded bytes. The [builder](../../tools/build_banked_tpa.py) requires 0100h plus the unpadded wrapper and both variants to stay below 7000h. That leaves a conservative 6,399 bytes of additional combined payload. This is a packing bound, not a runtime stack guarantee. Measure both layouts after adding formatting. Reserve the high report buffer transiently and check overlap against stack, relocated code and any live data.

## SDK

Use the [approved Q10 interface](../../specifications/MMS-Q10-INTERFACE.md) as the common source for versioned assembly constants, caller-linked helpers and byte-oriented C packing. Both production FORM tables matched all fourteen normal request lengths. INFO also accepts four bytes for owner reporting. UNMAP uses the high gateway with no block. The [probe](../../tools/studies/mmsphasef/client.mac) exercises eight distinct service selectors and both INFO layouts. It pins version 1.0 for this regression. Production callers should follow Q10 minor-version compatibility.

Document the address distinction prominently in the [quick start](../programmers/MMS.md). A low INFO request returned ADDRESS (03h) on both systems. All request and report spans must stay in 9000h–FCFFh. READ and WRITE payloads can start at 0100h. The padded test COM places its blocks high for clarity. Shipping utilities can reserve runtime workspace without padding their disk images. Keep mapping code, continuation and stack visible through direct UNMAP. Never return a live mapping to low code.

Before calling the SDK complete, compare all 15 operations across both bindings on both emulators, including a real 16-bit C compiler, four-byte handles and quantities, pointer checks, register preservation, invalid spans, error outputs, stale owners, high release and RSX forwarding. Retest absent systems and the 62K fallback. This study did not build the distribution SDK or qualify a C toolchain.

## Reproduction and next work

Build ordinary and enabled images into fresh directories using the [Phase E prerequisites](../../src/banked/mms/README.md). Run from the repository root with assertions enabled.

```sh
python3 tools/build_banked_tpa.py "$KIT103" "$PLAIN" --linear --rom "$ROM"
python3 tools/build_banked_tpa.py "$KIT103" "$ACTIVE" --linear --rom "$ROM" --mms
python3 tools/studies/mmsphasef/run.py "$PLAIN" "$ACTIVE" "$CPMSIM" "$RC2014" "$ROM" "$NEW_LOG_DIRECTORY"
```

[Results](../../tools/studies/mmsphasef/results.txt) list ordinary then enabled disk and IDE hashes followed by the ROM hash. Each active row contains initial, live and final tuples (objects, managed, free, metadata, pinned, reserved, payload), initial MAXALLOC and owner counts paired with charges. Warnings record incomplete-media observations and must be reviewed even on a successful runner exit. All images are copied privately and input hashes checked again.

Recommended order is boot recovery and packaging, shared discovery and SDK definitions, transient STAT and CONFIG, then combined qualification with saved drives, both layouts and the existing regression suite. Keep the RC profile experimental. Release approval remains separate.
