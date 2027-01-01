# Reproduce the session queue prototype

Start with the [prefix controls](../prefix/README.md) through comparison.json. Keep the same scratch directory w containing release, maintenance and manifest.json. Use the [emulator inputs](../kernel/README.md), ordinary executable paths CP_BIN and RC_BIN, and cpmtools. Run from the repository root with assertions enabled. No prototype images are committed. Use disposable copies only.

```sh
set -eu
export PYTHONPATH=tools:tools/ccp15
s=tools/audit16/submit
p="$w/prototype"
python3 -B "$s/build.py" "$w" "$w/manifest.json" "$p" > "$w/links.jsonl"
cp "$w/links.jsonl" "$p/"
unset SUBMIT_PROFILE
python3 -B "$s/run.py" "$CP_SOURCE" "$p/maintenance" "$p/observer" > "$p/cpmsim.jsonl"
for key in base/cpmsim-63 base/cpmsim-62 plain/cpmsim-63 tc/cpmsim-63
do
  SUBMIT_PROFILE="$key" python3 -B "$s/run.py" "$CP_BIN" "$p/maintenance" "$p/run-$(echo "$key" | tr / -)"
done > "$p/stock.jsonl"
python3 -B "$s/run.py" "$RC_BIN" "$p/maintenance" "$p/run-rc" "$ROM" >> "$p/stock.jsonl"
python3 -B "$s/check.py" "$p"
for name in links cpmsim stock
do
  cmp "$p/$name.jsonl" "docs/engineering/evidence/ccp16-submit/$name.jsonl"
done
```

For evidence replay alone, run `python3 -B tools/audit16/submit/check.py docs/engineering/evidence/ccp16-submit`. Replay checks coverage and relationships. Rebuild and compare the inventories to verify the actual media hashes. Paths in links.jsonl identify parent families, with control and image giving the SHA-256 before and after linking. A maintenance path denotes a disposable derivative of the pinned comparison build. None of these derivatives is an approved maintenance image.

An executable selects ordinary console tests. A source directory selects the base 63K cpmsim observer. The harness installs files only on temporary disks after matching the image. WBIG exceeds the TPA. WOK prints a marker and returns. WSIG signals failure via private F5h with DE=4253h. The successor variant first deletes, makes, writes and closes a replacement with one record. It must echo KEPT. All ordinary tests require a later WOK and prompt and reject UNREAD.

In cpmsim.jsonl, operation records C at CS_FILE. Tag and expected are 004Ah and 48FBh at rejection or signalled warm entry. Reason is the rejection character code, zero for other paths. Producer error probes set the returned status to FFh at 1FFFh after the real call and sample activity there. Their reason and expected fields are unused. User and restored sample the private user before settlement and at the endpoint. Final is the endpoint activity byte. Deletes counts private Function 19 entries in the observed interval. Prefixes, assoc, pds and dma count visits to the warm prologue, association return, PDS and CLEAN. Queue reports the post-run directory. Stopped means STOPQ. Resumed requires a subsequent program and prompt.

Injected counts a forced status or jump. The separate absent case fills the shell with HALT at refusal and parks before handoff. Before, after, failed and repeat set user 7. Before and after redirect to the cancellation vector on opposite sides of the delete. Failed substitutes FFh without issuing it. Repeat redirects at user restoration. Read forces the loader read result to fail. These are instruction-boundary experiments, not physical device failures.
