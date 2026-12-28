# CPX values held by an optional resident service

28 December 2026 · Banked engineering experiment · independent review pending

A reconstructed CPX can read and change **127 bytes** through a compact resident service on the existing three-owner core. No additional bank, common code or TPA reservation was needed. The lifecycle trial used the separate four-byte profile change from [PR #115](https://github.com/CPMArchives/BetterCPM-Banked/pull/115). Production images, the SDK and public function numbers remain unchanged.

## What was tested

| Configuration | COM bytes exercised | Resident MMS | Original core, 127-byte transfer | Experimental profile, lifetime | Existing CPX suite, experimental profile |
|---|---:|---:|---|---|---|
| cpmsim plain (cp) | 64,512 | absent | Pass | Pass | Pass |
| cpmsim active (cm) | 64,512 | 512 | Pass | Pass | Pass |
| cpmsim fallback (cl) | 63,488 | absent | Pass | Pass | Pass |
| RCZ80_std plain (rp) | 64,512 | absent | Pass | Pass | Pass |
| RCZ80_std active (rm) | 64,512 | 506 + 6 padding | Pass | Pass | Pass |
| RCZ80_std manual 6 (rl) | 63,488 | absent | Pass | Pass | Pass |

See [observations](results.json). These are developer emulator results. The active trials require the actual MMS marker, including explicit activation on fresh emulated MD0 on RomWBW. The compatibility column runs the existing check_banked_cpx.py suite with transient overrides hidden on private copies. It exercises ordinary RCP file operations, profile limits, invalid packages, console input, monitor retirement, large and oversized programs and reverse shutdown. It does not qualify every third-party package or physical machine.

### Access on the original system

The CPX runs in the normal private CCP context. The existing SHLL overlay resolves a service name via RR_ENTRY at 1400h, converts the returned gate to an ordinal and calls ROUTEX with operation 4. The probe follows that example. It takes S0, stride and the route address from the matching shell overlay at build time. It resolves the service again per command. No private pointer crosses banks. The public COM client uses ordinary Function 182. The private CALL 5 implementation still special-cases NDR. This test neither modifies that entry nor qualifies a general private Function 182 call.

A COM writes offset XOR A5h at all 127 positions. A maximum-size COM runs. QTEST checks every original byte, writes offset XOR 5Ah and reads back each change. A second maximum COM runs. Another COM checks every changed byte independently. The two patterns exercise both values of the high bit. The unchanged core is identified by the [existing media hashes](../2026-12-28-current-ccp.json). Probe files are added on disposable copies only.

### Storage accounting

STORE.RSX consumes a compact 256-byte Bank 2 slot. A 128-byte carrier includes a 42-byte handler. Its 128-byte workspace spends one byte on the selected address and high-bit flag. This leaves 127 bytes shared by all clients. This is demonstrated capacity for one provider. There is no claim that 127 is a platform limit or a per-CPX allowance. The service consumes one of seven optional admissions. Removal retires the ordinal until cold boot. The shell manager uses another admission when installed. Plain and fallback boots use the same mechanism.

The experimental profile control uses 215 bytes out of 222. Four additional bytes at 4FDAh–4FDDh follow profile compaction and leave three bytes. The build report counts only the code. A production layout would need to reserve the four explicitly. The current probe assigns fixed 28-byte slices by fixture identity. Four such slices would occupy 112 bytes. Only Q and U were exercised. Each slice has four seven-byte records covering root and three child depths. Each record uses a two-byte cooperative shell token, a service ordinal and one tested counter. The remaining three bytes are unused. The bulk and lifetime trials are separate uses of the same space.

### Lifetime and a reproduced failure

- Q counts up through ordinary calls, a full COM, duplicate load, a refused missing package, monitor GET and recovery from another CPX failing initialization. A separate public client reads Q's value of four. The failed initializer produces 3? and removal permits Q06.
- NEST saves its initial two-byte SHLL sequence in its own frame. The CPX reads it through SHLL operations 11 and 12. The observed sequence Q11, Q21, Q31, Q32, Q22, Q12 shows a new child counter at every depth and continuation on return. Q07 confirms the parent survived. This is a cooperative fixture, not a universal shell identifier.
- **Negative control on cpmsim plain.** Reinstalling SHLL restarts its sequence. Without the installation ordinal the second chain produced Q13, Q23, Q33, Q34, Q24, Q14. A new shell inherited a former shell's state. The revised trial checks the SHLL ordinal too. Each profile ran three chains, including reinstallation before the second and normal depth reuse before the third. All started fresh.
- Removing Q while U remains admitted preserves U02. Q reloads at Q01. Replacing Q on disk with the same stem and a different declared tag starts Q at Q01 again. U advances to U03. Removing CVAL makes Q return a refusal marker. Reinstalling the provider gives both packages fresh zero-backed values.
- Removal clears the profile tag. The next use clears the fixture slice when the tag differs. Shell changes reset the counter on first use. Old bytes can remain observable between events. This is logical reset of the tested value, without immediate erasure or access control.

## Interpretation and remaining risks

Retain reconstruction. The results justify evaluating a versioned, bounded state interface. Do not publish the internal addresses, reserve CVAL as a public ID or mandate this provider on the strength of these tests. A binary using the probe's private binding on another layout could fail. The identifier, tag and fixed package offsets are test conventions. A different binary reusing a tag can inherit values. Shell tokens are supplied by a cooperating test shell. The multi-call selector protocol assumes a single uninterrupted client. It has no interleaving protection, atomic commit, independent owner checks or general recovery after partial writes. The provider is volatile. No cross-boot persistence was attempted.

Before production, compare a checked copy service with loader-managed save/restore. Require package and shell identity issued by the system, explicit compatibility rules, checked capacity and refusal, rollback under interruption, removal cleanup and tests for concurrent ownership changes. Include service exhaustion, canceled sessions and unrelated same-tag carriers. Measure service latency. The current byte-at-a-time protocol is a feasibility instrument.

## Reproduction

Use a fresh export of Banked f4a66c59be1e3c811e97d641c0565509961434fb with this evidence directory copied into it. The original lifecycle builds used 6aebccdb, with identical src and build inputs for this test. Use the extracted 1.0.3 seed, Udo Munk z80asm, cpmtools, Python 3 and the emulators in the existing CCP qualification environment. Set KIT and LAB to absolute paths. LAB contains Banked-linear/cpmsim, RC2014/rc2014-usb and RC2014/RCZ80_std.rom. CONTROL, PROFILE and OUT must be separate new scratch paths. Never use live disks.

```sh
set -eu
export LAB KIT CONTROL PROFILE OUT
d=docs/engineering/evidence/cpx-provider
python3 -B tools/build_banked_13.py "$KIT" "$CONTROL" "$LAB/RC2014/RCZ80_std.rom"
git apply --check "$d/profile.patch"
git apply "$d/profile.patch"
python3 -B tools/build_banked_13.py "$KIT" "$PROFILE" "$LAB/RC2014/RCZ80_std.rom"
bash "$d/run.sh"
diff -u "$d/results.json" "$OUT/results.json"
```

The runner checks pinned disk hashes before private calls. If a digest changes, review the linked addresses before updating any fixture. Use the guest logs and raw transcripts in OUT to diagnose differences. Trials were run in parallel on separate scratch media. The runner serializes them for reproducibility. The negative control is expected to reproduce the stale sequence.
