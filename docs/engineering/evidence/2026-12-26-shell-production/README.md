# Nested shells for Banked 1.3 · engineering review

[Follow-up assurance and corrected images](assurance.md) · [Corrected guest results](assurance-results.txt)

The report below describes the original draft at 8b4463d1 before the helper recovery fix.

26 December 2026. Base tree 74a92d2c362a0265cac965de136162d7aa8b0fc0 at Banked main 8a38b347 after PRs #37 and #58. The owner authorized the three-level programme. The implementation and tests below are the author's work. Independent review is open.

[Selected console output](results.txt) · [Candidate decision](../../decisions/pending/2026-12-26-shell-production.md) · [Operator guide](../../../user/SHELLS.md) · [SDK](../../../../sdk/banked/shell/README.md) · [Flowchart](../../../user/SHELLS.svg)

## A · Lifecycle

The CCP records the resolved drive, lookup user and padded COM basename after a successful open. It preserves the caller's command environment. At input selection, SUBMIT and the multiple-command buffer take precedence. The next eligible shell action is a published line or one qualified reload attempt. A reloaded shell must claim its return. An abandoned registration, absent parent or unclaimed return discards the chain. An unrelated queued COM cannot inherit an interrupted claim. A temporary prompt retains the stack. WAKE re-enables return and SHCLEAR cancels every level.

A frame takes 36 bytes. The first ten identify the executable and the other 26 belong to its client. Three frames and the header fit in the large RSX's normal workspace. The last 128 bytes of that allocation carry a staged command only while SHLL owns a live frame. The manager refuses generic deferred copies to SHLL and inspects its depth before either removal or replacement. Generic references and pending callbacks retain their own lifetimes. No high capability bit is reserved. This refines the [ownership study](../2026-12-26-shell-owner/README.md) and the [session study](../2026-12-26-shell-session/README.md).

## B · SDK

SHOPEN selects registration or one-time claim. A grant comprises the admission page, a nonzero 16-bit sequence and the depth. Every successful registration or claim advances the sequence. The test on a fresh service consumed all 65,535 values and verified that the next request left depth zero and the counter at FFFFh. Exit and retry after a fresh admission are possible. This is a cooperative SDK. A program calling the private gate directly is outside the interface.

SHRUN rejects an empty line, 126 bytes or an embedded control before staging. A 125-byte line passes through ordinary command processing. The guest verifies all 26 state bytes at each nested return. The actual FILES example launches ECHO with a selected filename and marks the row again on return.

## C · Source and resource limits

The build uses a dedicated front end. It links the CCP reader and the optional manager before normal integrity checks. The reader occupies 72 bytes at 11B8h–11FFh. A 384-byte helper plus padding and CRC occupies four records. It borrows 1C00h–1DFFh in Bank 0 after command expansion. Each acquisition or successful COM open reads the helper, including with SHLL unloaded. The caller-visible TPA and the fixed MMS kernel do not grow. The manager fills its 2,048-byte slot exactly. SHLL uses 402 of 436 code bytes in a 512-byte carrier and one 768-byte allocation in Bank 2.

| Emulator and selection | TPA bytes verified | MMS fixed bytes | Free MMS bytes before and after the main chain |
| --- | ---: | ---: | ---: |
| cpmsim high | 64,512 | 512 | 122,240 |
| cpmsim fallback | 63,488 | Inactive | Inactive |
| RC2014 RomWBW automatic | 64,512 | 506 | 244,992 |
| RC2014 RomWBW forced | 63,488 | Inactive | Unavailable |

The old stride assumption missed the four-byte cpmsim high gates. The first dispatch into the unrelocated worker reported invalid PDS. The link now uses the assembled gate spacing and MP07. The original cold verifier stays at 3CF8h. Tests use the images built from source, including the normal dual-disk selector.

## D · Compatibility

All four profiles passed the main and Digital Research cases. Each ran seven maximum-size COMs across these two suites. One execution was after unload. Six were nested returns from the third level. A separate fourth-level request failed cleanly. The scripts used both bundled SUBMIT and the pinned 1,280-byte original under the private name DRI.COM. The XSUB case fed a Function 10 line to a child. Other coverage includes Ctrl-C, pending commands, queued work after abandonment, rejection of active removal and replacement, preserved ordinary holds, one callback delivery, qualified A7 re-entry from A0, paused unload, repeated clearing, a missing executable and a return that never claims. The cpmsim cases also exercised a damaged helper CRC on both disks and a missing high-profile MMSINIT. Restoring the helper allowed the maximum COM to run. The stock ROM was unchanged. No physical board participated.

The optional ECP experiment uses the [loader-gap fixture](../2026-12-26-ecp-loader-gap/README.md). It adds 172 bytes of core and 107 bytes of reply code in private space. The first version moved the verifier by a byte. Shortening a branch over one JP in the isolated fixture preserved its location. The normal MMS integrity check remained enabled. The guest runs RUNMAX at depth three and checks resolver count, maximum-size execution and the return order. The ECP run passed once per profile, bringing the measured total to 32 maximum-size executions. The ECP build is separate from the evaluation disks. It does not qualify the newer hybrid accounting protocol or a combined file-association release.

## E · Reproduction and independent review

Use Python 3, z80asm 2.1, cpmtools, the same 1.0.3 seed as the [MMS study](../2026-12-26-shell-session/README.md), the linear cpmsim executable, EmulatorKit rc2014-usb and RCZ80_std 3.6.0. The seed's 800K drive A has SHA-256 6d2893fb50831e3beb3d12e573b40da835336c119cfd0e51f681af48bb086300. Use new output directories. The ROM, seed, executables and original DRI utility are external test inputs. Run on disposable emulated media only. The high RomWBW test claims a disposable MD0 after detaching it. Never direct the runner to a live system.

```sh
python3 -B tools/build_banked_shells.py "$KIT" "$OUT" --rom "$ROM"
(cd "$OUT" && shasum -a 256 -c Shell-SHA256SUMS)
check=tools/shell13/check.py
for k in 62 63
do
  disk=disks/drivea.dsk
  if [ "$k" = 62 ]; then disk=62/disks/drivea.dsk; fi
  python3 -B "$check" "$OUT/$disk" "$OUT/c$k" "$CPMSIM" "$k" --extended --dri "$DRI"
  python3 -B tools/shell13/media.py "$OUT/$disk" "$CPMSIM" "$k"
  python3 -B "$check" "$OUT/Banked-Boot.img" "$OUT/r$k" "$RC" "$k" --rom "$ROM" --extended
  python3 -B "$check" "$OUT/Banked-Boot.img" "$OUT/d$k" "$RC" "$k" --rom "$ROM" --dri "$DRI" --dri-only
done
python3 -B tools/shell13/ecp.py "$KIT" "$ECP" --rom "$ROM"
for k in 62 63
do
  disk=disks/drivea.dsk
  if [ "$k" = 62 ]; then disk=62/disks/drivea.dsk; fi
  python3 -B "$check" "$ECP/$disk" "$ECP/c$k" "$CPMSIM" "$k" --ecp
  python3 -B "$check" "$ECP/Banked-Boot.img" "$ECP/r$k" "$RC" "$k" --ecp --rom "$ROM"
done
```

The first serial driver sent the complete response in one write. The emulated UART retained just the return key. Pacing each character against its echo corrected the test. The original long-line fixture also exceeded the assembler's source-line width. It now uses DS for the repeated bytes. The driver checks guest output in order. Results omit prompt redraws and firmware banners. Console hashes identify individual runs and can vary with timing.

A build with the option off produced byte-identical media to a clean checkout of the base. The corresponding SHA-256 digests follow.

```text
ebc0810aca3c7f236d8c8f12bb125ac64a4deb149345ccf39341b2922c33ab76  cpmsim-62
a04b67695622c9ce3f75c0834c3be08104c5bb0a24189992b9d3179ae3cea3e3  cpmsim-63
e66890b8e097ef2aba5255b2c2ac3e2ca3cba1ece6a41144afbfa845aa5c611f  RomWBW-dual
```

Reviewers should reproduce all four cases from the proposed revision, inspect slot lifetime and interruption points, and check shared workspace use against concurrent CCP changes. Recheck the final console prompt after EDR-1102 lands. The driver matches the base revision's cursor redraw. A stable drive, user area and name cannot identify a substituted binary on changed media. Media-change handling and field latency on physical drives remain open.

## F · Publication preparation

The optional wrapper creates two cpmsim disks, dual RomWBW media, Shell-SDK.zip and Shell-SHA256SUMS. The package reads the commands back from all three images and requires identical files. Reassembling the extracted kit reproduced MENU (795 bytes), FILES (970), WAKE (353), SHCLEAR (353) and the 402-byte service with matching packed RSX. The archive includes editable diagrams and the operator and SDK guides.

### Proposed release note

MENU can start FILES, FILES can launch a full-size application, and leaving the application returns through the same two screens. Press P for a temporary CCP and type WAKE to return. SHCLEAR abandons the whole stack.

### Release status

This is a 1.3 feature candidate based on the current main tree. The underlying study images retain their existing version banners. Before public distribution, integrate with the selected release baseline, repeat qualification on that revision, obtain independent assessment, reconcile pending decisions centrally, review the release check and obtain release authorization. No public disk, version tag or website update is included here.
