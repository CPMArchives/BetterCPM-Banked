# PR #66 assurance follow-up

[Corrected guest results](assurance-results.txt) · [Recovery decision](../../decisions/pending/2026-12-26-shell-helper-recovery.md) · [Original report](README.md)

The integrated source is the 1.3 shell candidate on main 8a38b347. The initial PR tree matched the checkout byte for byte. No additional main commits intervened at the start of this campaign. This is implementer verification. Independent assessment remains open.

## Defect and correction

On the original 63K cpmsim disk a helper checksum error printed a diagnostic but VER /V still ran. The original test only checked the diagnostic and subsequent recovery. Executing the COM without refreshing the shell identity could attach it to an earlier launch.

The corrected reader accepts a COM launch only after a valid read and CRC. On failure it restores the lookup context and takes the warm return without returning through potentially damaged helper code. It latches the error at 11BAh. The first successful service lookup clears interrupted state before permitting a claim or command. A failed clear leaves the latch set. This behavior also affects ordinary COMs in shell-enabled images. The operator must restore readable media and restart any abandoned shells.

The 72-byte reader and 512-byte overlay allocation are unchanged. The helper occupies 403 bytes before padding and CRC. All four core copies had a clear latch and a valid helper CRC. Each 63K fixed slot at disk offsets D580h through D77Fh matched the pre-fix image byte for byte. cpmsim consumes 512 resident bytes and RomWBW consumes 506 with six padding bytes. The 62K fallbacks keep MMS inactive. The packaged RSX, four applications, SDK include and sample configuration also matched the original.

## Acceptance checks

The four media runs paused MENU, changed one padding byte on a private disk after boot, required SH IO and rejected any TPA report from VER /V. After restoring the byte they required WAKE to refuse the stale return, the maximum COM to pass and the installed service to unload. cpmsim 63K additionally passed with MMSINIT missing. That check exercises a missing system file separately from the four live CRC faults. A physical read failure was not injected.

The main suite included both SUBMIT implementations and XSUB. It checked interrupted ownership, active unload and replacement refusal, Ctrl-C, drive and user selection, 125-byte transport, paused return, a missing executable, a fourth registration, the 65,535-grant boundary and ordinary holds and callbacks. The separate loader-gap ECP fixture exercised one resolver invocation at depth three. No hybrid accounting or broader file-association integration is implied. All media were disposable emulator copies.

## Reproduction

Use the [original build and test commands](README.md) with the current checkout. To reproduce the combined run, append the DRI input to each extended RomWBW command and omit the separate DRI-only run. For each layout also run the following against the IDE image with its header intact.

```sh
python3 -B tools/shell13/media.py "$OUT/Banked-USB.ide" "$RC" "$k" --rom "$ROM"
```

A second source build reproduced both cpmsim images, the raw dual boot disk and the IDE image. The disabled builds retained all three base digests reported in the original review. Guest output is excerpted in order with SHA-256 identities for the input media and the complete run logs. Host timing can change console digests.

The stable DU and filename rule cannot detect an executable replaced in place. The final distribution baseline, physical hardware, and compatibility with future changes to the console redraw still require separate treatment. This review provides no authority to merge, release or accept those limitations.

## Results

All four combinations passed. Each executed seven maximum-size COMs in the integrated run, one in the ECP run and one after helper repair. The separate missing-MMSINIT case added one more on cpmsim 63K. Total verified maximum-size executions in this campaign were 37. The two active MMS profiles reported unchanged free counts before and after the main chain, 122,240 bytes on cpmsim and 244,992 on RomWBW.
