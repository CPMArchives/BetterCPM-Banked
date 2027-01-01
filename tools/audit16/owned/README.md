# Banked 1.6 SUBMIT session ownership prototype

The guest now protects the caller's user number before selecting user zero. In four disk Abort probes, warm recovery restored user 7 exactly once and stopped before shell handoff. In the earlier local experiment, all four reached the shell as user zero. The same four Retry cases completed their file operation, restored user 7 and published the correct result.

This is an opt-in local experiment following draft PR #157 at af6e0c3f. The linker rebuilds from the same pinned pre-prototype images, replacing the previous experimental overlay. No change to the draft, maintenance tree or distribution is required.

## What runs

[Reader](reader.mac) passes the actual Close or Delete number in B and C. The former A0 wrapper at 208Eh now passes B=80h for Open, sequential Read and cleanup operations. Cancellation uses B=0 and C=19. [OWN](session.mac) saves the immediate private user from 6CEFh into the session activity byte at 004Ah. BDOS calls use private entry 6000h. No producer user snapshot remains at CS_USER. A normal return still uses the caller stack. Nonlocal recovery needs neither that stack nor the shell.

| Activity in hex | Warm behavior |
|---|---|
| 00 | Idle |
| 80–9F | Restore the low five user bits once and stop. Never reissue the file call. |
| C0–DF | Restoration has been claimed. Stop immediately, even if the call has just returned. |
| 10 | Successful Close. Cancellation may delete an unread tail if continuity survives. |
| 13 | Successful final Delete. Cancellation clears without a second delete. |

The guard replaces the latch load immediately after the existing 23-byte recovery prefix and returns its original value for normal settlement. Both ordinary warm entry and cancellation pass the guard. A C7h marker means the session claimed restoration of user 7. It does not certify completion. Interruption just before Function 32 leaves user zero selected at STOPQ. Interruption at its return leaves user 7 selected at the same stop. This conservative behavior avoids guessing which side of the call was reached. There is no automatic resume from STOPQ.

The normal path accepts directory statuses 0–3 for publication and only zero for cancellation. [FINISH](extra.mac) returns the existing status to earlier reader calls and clears their reservation. The publication store at 4C83h is the first moment a completed command becomes visible. The following RET is at 4C86h. The service relies on the private Function 32 implementation setting the requested user before it returns. Silent corruption or a wrong return is outside the test model.

## Placement and limits

The [linker](build.py) checks all parent hashes and repackages only the default 8,704-byte BCP1 slot. [Installation](install.mac) and [patching](patch.mac) copy 113 bytes to 4C1Bh–4C8Bh and 41 bytes to 190Fh–1937h. The latter reuses part of the completed launch installer, before RESUME at 197Bh. The two original messages occupy 1938h–195Ch. Entering either retired start parks. This is a new lifecycle assumption for cold reload and replacement processors. It needs independent review. The normal boot still trusts the default package seed. No TPA, stack reservation, disk format or public entry allocation changes. Stack high-water marks and timing have not been measured.

## Evidence

* [40 links](links.jsonl) cover 20 maintenance and 20 release-control copies. These are build checks only.
* [70 producer boots](observed.jsonl) include 50 Close or Delete cases and 20 Open or Read cases on base cpmsim-63. They use a submitted USER 7, then WBIG with or without an unread tail. The simulator parks at the first observed endpoint. The four shell-absence probes fill 1E00h–3FFFh with HALT at a forced exit. Two further probes force a second exit during recovery. Open and Read were probed separately. Cold cleanup and malformed-input cleanup share the wrapper and lack separate injected-fault campaigns.
* [13 regression boots](cancellation.jsonl) cover refusal, cancellation, producer status errors, loader read failure, replacement queues, re-entry and shell absence. [20 ordinary cpmsim boots](ordinary.jsonl) cover base 62K and 63K plus plain and TC 63K. Ordinary cases require another program and prompt.
* [Five ordinary RomWBW boots](romwbw.jsonl) on base 63K covered direct refusal, tail, final, signalled failure and a replacement queue. All reached the following program and prompt. The first completed run used rc2014-usb SHA-256 1401c578b09767b06a9791835c0d4da336de3ac308a691bffbfdc5560c8135c6 and Phase A ROM d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb. Two exploratory timing runs waited for the recovery menu before submitting the disk number with Enter. Both timed out at the disk selector. The replay sends Enter at the selector. A 55-second startup diagnostic ended at the banner on both the draft and prototype. The ordinary harness allows 300 seconds for the prompt. The five result records matched byte for byte on the draft emulator (847abac8ffd1a2c0c5d1c7f436347591256c6f76d5d4e459eb940f5037a2a21e) and a third emulator (e613d8d40780ae786a5c70ba6cd5e8e0fb04b60321e1421e66253bc8c33f1475) with an explicit second Enter at the recovery menu on the latter. These repeats are excluded from the 25 ordinary boot cases. RomWBW supplies console results only.
* The disk probes replace a BIOS success status at 6C70h after the first directory read or write. The guest handles Abort or Retry. A reported write error can follow an actual disk change. All other forced exits are instruction-boundary experiments. No physical device failures or arbitrary interruptions inside BDOS are established.

The probe event columns are hexadecimal PC followed by decimal original operation, C, A, user, activity, continuity and flags. End gives PC, user, activity, injection and second injection. Selectors ffff, ff00, 6c70 and 6c71 mean uninterrupted, FFh returned from the file call, directory read fault and directory write fault respectively. Other selectors name the forced PC. Ordinary entry is 4C03h and cancellation is 4C0Fh. The vector field applies only to forced entries.

## Replay

Run from this folder with assertions enabled. Use Python 3, z80asm, cpmtools and the same host C toolchain. The [checker](check.py) needs only the local evidence. For new boots, use an absolute repository path, the prefix controls with both composed families, the prior submit links.jsonl and a fresh scratch directory. LAB is a copyable PR #157 cpmsim observer lab containing z80core, iodevices and cpmsim/srcsim. The scripts rebuild disposable lab copies.

~~~sh
python3 -B check.py .
sh link.sh "$repo" "$controls" "$prior_links" "$scratch/images"
cmp links.jsonl "$scratch/images/links.jsonl"
python3 -B verify-layout.py "$controls" "$scratch/images"
for kind in producer cancel ordinary
do
  cp -R "$LAB" "$scratch/$kind"
done
sh build.sh "$scratch/producer"
sh replay.sh "$scratch/producer/cpmsim/cpmsim" "$scratch/images/maintenance/base/cpmsim-63/drivers.img" > "$scratch/observed.jsonl"
python3 -B cancel.py > "$scratch/cancel.h"
sh build.sh "$scratch/cancel" "$scratch/cancel.h"
export PYTHONPATH="$repo/tools:$repo/tools/ccp15"
OBSERVE=1 python3 -B stock.py "$scratch/cancel/cpmsim/cpmsim" "$scratch/images/maintenance" "$scratch/observer" > "$scratch/cancellation.jsonl"
sh clean.sh "$scratch/ordinary"
sh stock.sh "$repo" "$scratch/ordinary/cpmsim/cpmsim" "$scratch/images" "$scratch" > "$scratch/ordinary.jsonl"
python3 -B stock.py "$RC_BIN" "$scratch/images/maintenance" "$scratch/rc" "$ROM" > "$scratch/romwbw.jsonl"
cp links.jsonl "$scratch/"
python3 -B check.py "$scratch"
~~~

[Decision candidate](../../../docs/engineering/decisions/pending/2027-01-01-banked16-owned-submit.md) follows EDR-0861. The candidate was checked against 1,175 permanent records. No independent assurance, risk acceptance, merger or release publication follows.
