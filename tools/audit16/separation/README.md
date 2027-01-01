# Reproduce stable-address source separation

Requires the released build seed, Python 3, Git, z80asm and cpmtools. Use fresh directories outside checkouts. Build tools require assertions enabled. These commands create development images only; never install them on user media.

At the separation revision:

```sh
python3 -B tools/test_console_owners.py
python3 -B tools/check_console_owners.py
bash tools/ccp15/build.sh "$KIT" "$RELEASE_SEPARATED"
```

Use the exact maintenance candidate `ccb716f091a49939e871e58a37418431409f913a` for both compatibility trees. Do not take the other thread's changing working directory as a reproducible input. The candidate must be available in Git; fetch its published branch when available or use an authorized local commit source. The known correction was not independently qualified at the time of this experiment.

```sh
git worktree add --detach "$CONTROL_SRC" ccb716f091a49939e871e58a37418431409f913a
git worktree add --detach "$TRIAL_SRC" ccb716f091a49939e871e58a37418431409f913a
git diff fafbbb206c0d13ec4437aa19e7330a668415d064 HEAD -- . ':!docs' ':!tools/audit16/separation' ':!tools/banked_cpx.py' > "$DELTA"
git -C "$TRIAL_SRC" apply --whitespace=error "$DELTA"
```

The sole manual product reconciliation retains the maintenance-specific input address, reader changes and banners. Change its existing input staging target without replacing the rest of `banked_cpx.py`:

```sh
python3 - "$TRIAL_SRC" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1]) / 'tools/banked_cpx.py'
text = p.read_text()
old = "change(bank/'console.mac', 'LINEBUF EQU"
if text.count(old) != 1 or "'LINEBUF EQU 0245CH'" not in text:
    raise SystemExit('Review the maintenance input contract before reconciling')
p.write_text(text.replace(old, "change(bank/'application-input.inc', 'LINEBUF EQU"))
PY
(cd "$CONTROL_SRC" && bash tools/ccp15/build.sh "$KIT" "$MAINTENANCE_CONTROL")
(cd "$TRIAL_SRC" && bash tools/ccp15/build.sh "$KIT" "$MAINTENANCE_SEPARATED")
python3 -B tools/audit16/separation/compare.py "$RELEASE_SEPARATED" "$MAINTENANCE_CONTROL" "$MAINTENANCE_SEPARATED" "$RESULTS"
diff -u docs/engineering/evidence/ccp16-source-separation/comparison.json "$RESULTS/comparison.json"
```

The collector compares all 20 release images with the archived release hashes and all 20 maintenance images directly with their fresh candidate control. It checks component/memory maps, budget metadata, existing maintenance symbols, sixteen staged source-owner contracts and the compiled input buffer arguments. No absolute build paths are written into the output.

The original experiment used an isolated copy of the released product/build inputs with the candidate's four changed product files restored from its exact commit: `tools/banked_cpx.py`, `tools/banked_release_media.py`, `tools/ccp15/frontend.inc` and `tools/ccp15/integrate.py`. Other Phase C tooling in that source snapshot did not execute as product modifications. The worktree commands above build the candidate directly and avoid depending on the original temporary snapshots.

No emulator runs are part of this comparison. Binary equality preserves each control's behavior and limitations. It does not qualify the correction or improve release 1.5's input lifetime. The main separation build deliberately retains the release placement for comparison; it must not be distributed as repaired media. Repeat the paired comparison on the final qualified correction if its product files differ.

The earlier `tools/audit16/execution/review.py` is pinned historical source evidence. Run it at its recorded parent revision; it intentionally refuses implementation changes. Do not rewrite its historical hashes to make this branch pass that older study.
