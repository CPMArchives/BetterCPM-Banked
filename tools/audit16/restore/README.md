# Conditional SUBMIT restoration in a linked Banked 1.6 image

This experiment follows draft #159 at aa36b595. It builds from the same 40 pinned pre-prototype controls. The booting guest installs the repair from its default BCP1 package. No observer supplies repair instructions or changes the guard branch.

## Behavior

[The session](session.mac) still records the immediate private user before borrowing user zero. On ordinary completion it restores through Function 32, then publishes a successful Close or Delete. The recovery guard runs after the existing warm checks on ordinary warm entry and cancellation.

| State on re-entry | Action |
|---|---|
| 80h–9Fh, borrowed | Claim restoration, call Function 32 once and stop. |
| C0h–DFh, restoration claimed, live user zero, saved user nonzero | Store the low five saved bits into UB_USERNO at 6CEFh and stop. |
| C0h–DFh, live user nonzero or saved user zero | Leave the live user alone and stop. |
| Other high-bit marker | Stop without writing the user. |

Every interrupted restoration retains the marker. The guard never reissues a file operation, retries the BDOS dispatcher, publishes an uncertain result or hands off to the shell. The repair works before or after the private setter's store at 633Ch. A further exit before the repair store at 4C9Bh can repeat the check. After that store, the live nonzero value prevents a second write.

**Trust limit.** This requires exclusive ownership, intact session code and a trustworthy marker. In a deliberately corrupted C7h to C6h case, the stopped guest selected user 6. An invalid E7h left user zero selected. A conflicting live user 5 remained untouched. These are negative controls, not successful restoration. There is no automatic resume or claim of safety under arbitrary corruption.

## Installation

The [linker](build.py) validates the private setter, the cold clear sequence and both FCB layouts. It changes only the 8,704-byte BCP1 slot and recomputes its CRC. The [first stage](install.mac) now occupies 3F18h–3F32h. Some of those bytes are the tail of the cold B2 FCB. Its name is untouched. The original cold routine clears the extent fields from 3F0Fh on cpmsim or 3F18h on RomWBW before opening B2. This reuse is limited to the checked default cold path.

The 134-byte service seed occupies 3F33h–3FB8h below V_HEAD. It copies to 4C1Bh–4CA0h, leaving three bytes before the earliest cancellation veneer. The original service entries and both message addresses stay fixed. The 21 new bytes match the earlier emulator-installed routine. No extra stack frame, bank, task, public entry or file format is introduced. TPA limits are unchanged. Cold reload, replacement shells, physical hardware, stack margins and timing remain unqualified.

## Evidence

[Layout verification](verify-layout.py) checks all 40 image pairs against [link records](links.jsonl), including the original repair digest. Link counts are separate from boots.

* [Recovery traces](results.jsonl) cover 298 boots on base cpmsim-63. Two uninterrupted controls provide the actual PC lists from the restoration claim through the publication store. The sweep interrupts 65 Close and 62 Delete boundaries through each of two warm vectors. Of these 254 cases, 168 repaired user 7 and 86 found it already restored. All stopped under user 7. Twenty further cases interrupt the repair itself. Twelve vary the saved user across 0, 1 and 31. Ten test conflicting state, malformed and plausible marker corruption, shell absence and interruption during earlier abort recovery.
* [Producer traces](observed.jsonl) cover 70 boots including disk Abort and Retry, Open, Read and the first instruction after successful publication. [Cancellation traces](cancellation.jsonl) cover 13 more, including re-entry before the restoration call. That case now stops as user 7 after one deletion.
* Ordinary runs cover [20 cpmsim boots](ordinary.jsonl) and [five RomWBW boots](romwbw.jsonl). These require a subsequent program and prompt. RomWBW uses the draft simulator and Phase A ROM. Only cpmsim supplies internal counts.

The [recovery observer](recovery.h) compares all 134 resident bytes with the linked seed at the selected command. It forces exits at instruction boundaries and parks execution at the measured endpoint. Such exits do not demonstrate spontaneous interruption within Function 32. Trace columns give PC in hex, then decimal C, A, live user, activity and injection ordinal. End gives PC, user, marker and two injection flags. Variant 1 is normal, 2 changes the live user, 3 supplies E7h, 4 fills the shell with HALT, 5 supplies C6h and 6 first aborts after the file call. Queue presence does not certify file integrity.

## Replay

Run both checkers from this directory with assertions enabled. For new runs use Python 3, z80asm, cpmtools and the host C toolchain. Supply absolute paths for the checkout, prefix controls with both composed families, a fresh scratch directory, the PR #157 observer lab and the RomWBW emulator and ROM. The build scripts modify only disposable lab copies.

~~~sh
python3 -B check.py .
python3 -B verify-recovery.py
prior_links="$repo/tools/audit16/owned/links.jsonl"
sh link.sh "$repo" "$controls" "$prior_links" "$scratch/images"
cmp links.jsonl "$scratch/images/links.jsonl"
python3 -B verify-layout.py "$controls" "$scratch/images"
for kind in producer cancel ordinary recovery
do
  cp -R "$LAB" "$scratch/$kind"
done
sh build.sh "$scratch/recovery" recovery.h
python3 -B recovery.py "$scratch/recovery/cpmsim/cpmsim" "$scratch/images/maintenance/base/cpmsim-63/drivers.img" > "$scratch/results.jsonl"
python3 -B verify-recovery.py "$scratch"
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
