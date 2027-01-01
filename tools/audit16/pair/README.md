# Full SUBMIT marker check in a linked Banked 1.6 image

The default guest now checks both phase and user before deciding whether a restoration is pending. In particular, C7h changed to 47h with the original complement 38h stops at 4C1Bh on either warm vector. Neither path dispatches the low tag or reaches shell handoff. The same check catches C7h changed to C6h before the guest selects user 6.

This opt-in experiment follows draft #160 at 719ec826. It uses the same pre-prototype image controls and leaves the previous experiments intact. No distribution images are included.

## Invariant and failure policy

[The validator](pair.mac) loads the complement from 5860h, inverts it, compares it to 004Ah and returns the checked snapshot in A. A disagreement or illegal encoding goes directly to STOPQ. The state-specific readers allow only the subset needed by the caller.

| Primary | Complement | Meaning |
|---|---|---|
| 00 | FF | Idle |
| 10 | EF | Shortened queue closed, conditional cancellation possible |
| 13 | EC | Final file deleted |
| 80–9F | 7F–60 | User borrowed |
| C0–DF | 3F–20 | Restoration claimed |

[The session](session.mac) checks the pair before warm phase selection, cancellation, borrowing, the file call, restoration and publication. [The auxiliary service](extra.mac) confirms the live user on return and handles earlier reader operations. For a valid claimed pair, a nonzero saved user and live zero still permit one conditional repair before stopping. An invalid pair never authorizes that repair. User zero can remain selected at a hard stop. A late fault after the setter argument is already validated may allow that checked user to be written. The return check blocks publication on disagreement.

WRITEQ updates the complement first, then the primary and reads the pair back. A nonlocal exit between different states leaves a mismatched pair. The hard stop intentionally sacrifices availability. There is no automatic correction. It is impossible to determine which copy was damaged from disagreement alone.

**Limit of the guarantee.** One changed stored byte of a stable pair cannot produce another valid pair. Changing both consistently did select user 6 in six negative controls. Stale valid pairs, corruption of the original sample or registers, concurrent writers, and a fault combined with a torn update are outside this guarantee. The check is not a transaction or a protection against arbitrary memory damage.

## Linked placement

[The installer](install.mac) runs from 3F33h without a stack. It copies 318 bytes from the initially empty command pool at 218Dh, then zeros all 512 pool bytes before transferring to the original cold B2 path. The cold launch path has already zeroed page zero. The installer initializes the complement to FFh. No FCB extent space is needed for the installer in this version.

| Bank 0 range | Purpose |
|---|---|
| 190Fh–197Ah | 108 bytes of auxiliary code and refusal messages before RESUME |
| 4C1Bh–4C96h | 124 bytes of session code before the original cancellation vector |
| 5800h–5855h | 86 bytes of pair accessors in the completed cold installation check |
| 5860h | Complement byte immediately below the ECP messages |

The new cold overlay is a lifecycle assumption. The original installation check in src/banked/install.mac must finish first. Direct re-entry at 5800h parks. A cold reload must restore the original code before reuse. Qualification of public cold reboot and recovery remains open. [The linker](build.py) checks pinned hashes, placement bounds, setter bytes and hook sites. Editor acquisition at 4866h and the cold cleanup at 20CAh reset through a validated transition. Command accounting at 4875h and the F5h notice at 032Dh or 032Eh consume only checked low states. The public ABI, BCP1 slot size, TPA limits and disk format are unchanged. Extra calls, stack margin, timing, replacement shells and hardware remain unqualified.

## Evidence

* [40 image pairs](links.jsonl) cover maintenance and release-control copies. [The layout checker](verify-layout.py) interprets the installer's copy and store instructions and verifies the hooks, pool clear, seed destinations and unchanged bytes outside BCP1.
* [370 marker boots](marker.jsonl) include 296 disagreement stops, 68 intact cases and six deliberately consistent wrong pairs. The stops cover 240 user or secondary-byte faults, 32 phase or tag substitutions, 12 split updates across both vectors and 12 late changes. A split before the final Delete leaves the queue present because no file operation occurred.
* [48 directed entries](hooks.jsonl) redirect a damaged active pair to eight actual consumers with primary 00h, 10h or 13h. All stopped. These are synthetic entries, separate from end-to-end boots.
* [The restoration sweep](sweep.jsonl) counts instruction occurrences, including repeated visits to the same PC. Two uninterrupted controls supplied 150 Close and 147 Delete boundaries with a stable C7h/38h pair. Both warm vectors at every boundary produced 304 repairs and 290 skips. All 594 stopped under user 7. Twenty further tests interrupted the repair a second time and committed once. This sweep excludes split pairs, which have separate probes.
* [The installed validator test](exhaustive.json) exercises every byte pair at four guest entry points in one disposable boot with a synthetic return address. READQ accepted 67 pairs, LOW three, GETB and GETC 32 each. Every other input stopped. [The independent model](model.py) checks all 34,170 single-byte substitutions from legal stable states and 320 half-written transitions.
* Regression evidence includes [70 producer boots](observed.jsonl), [13 cancellation boots](cancellation.jsonl), [20 ordinary cpmsim boots](ordinary.jsonl) and [five RomWBW boots](romwbw.jsonl). Ordinary cases require a following program and prompt. RomWBW uses the draft simulator and Phase A ROM. Only base cpmsim-63 supplies internal fault traces. The cancellation observer redirects the PC once instead of replacing an instruction shared with the recovery path. The older observer looped on that shared instruction in the initial trial.

These are developer tests. Forced exits do not establish spontaneous interruption at every point. The observers compare the guest code with the linked seed before the marker and sweep probes. They modify test data or the PC to inject faults and park at the measured endpoint. They do not install the pair logic. Queue presence does not establish file integrity.

## Replay

Use Python 3 with assertions enabled. Run from this folder. The two evidence checkers need no emulator.

~~~sh
python3 -B check.py .
python3 -B verify-pair.py .
~~~

For new runs use absolute paths for the repository, prefix controls, an empty scratch directory, a copyable PR #157 cpmsim observer lab, RC2014 executable and ROM. The build scripts replace simulator files in disposable lab copies only. The native toolchain, z80asm and cpmtools are required.

~~~sh
set -eu
sh link.sh "$repo" "$controls" "$repo/tools/audit16/restore/links.jsonl" "$scratch/images"
cmp links.jsonl "$scratch/images/links.jsonl"
python3 -B verify-layout.py "$controls" "$scratch/images"
cp links.jsonl model.json "$scratch/"
image="$scratch/images/maintenance/base/cpmsim-63/drivers.img"
for kind in marker exhaustive sweep producer cancel ordinary
do
  cp -R "$LAB" "$scratch/$kind"
done
for kind in marker exhaustive sweep
do
  sh build.sh "$scratch/$kind" "$kind.h"
done
python3 -B marker.py "$scratch/marker/cpmsim/cpmsim" "$image" > "$scratch/marker.jsonl"
python3 -B hooks.py "$scratch/marker/cpmsim/cpmsim" "$image" > "$scratch/hooks.jsonl"
python3 -B marker.py "$scratch/exhaustive/cpmsim/cpmsim" "$image" exhaustive > "$scratch/exhaustive.json"
python3 -B sweep.py "$scratch/sweep/cpmsim/cpmsim" "$image" > "$scratch/sweep.jsonl"
python3 -B verify-pair.py "$scratch"
sh build.sh "$scratch/producer"
sh replay.sh "$scratch/producer/cpmsim/cpmsim" "$image" > "$scratch/observed.jsonl"
python3 -B cancel.py > "$scratch/cancel.h"
sh build.sh "$scratch/cancel" "$scratch/cancel.h"
export PYTHONPATH="$repo/tools:$repo/tools/ccp15"
OBSERVE=1 python3 -B stock.py "$scratch/cancel/cpmsim/cpmsim" "$scratch/images/maintenance" "$scratch/observer" > "$scratch/cancellation.jsonl"
sh clean.sh "$scratch/ordinary"
sh stock.sh "$repo" "$scratch/ordinary/cpmsim/cpmsim" "$scratch/images" "$scratch" > "$scratch/ordinary.jsonl"
python3 -B stock.py "$RC_BIN" "$scratch/images/maintenance" "$scratch/rc" "$ROM" > "$scratch/romwbw.jsonl"
python3 -B check.py "$scratch"
~~~
