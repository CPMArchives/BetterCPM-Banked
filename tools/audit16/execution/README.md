# Reproduce the execution and return source study

From the repository root, run:

```sh
python3 -B tools/audit16/execution/review.py --output /tmp/ccp16-return-review
diff -ru docs/engineering/evidence/ccp16-execution-return/sources.json /tmp/ccp16-return-review/sources.json
diff -u docs/engineering/evidence/ccp16-execution-return/source-review.csv /tmp/ccp16-return-review/source-review.csv
diff -u docs/engineering/evidence/ccp16-execution-return/composed-order.mac.txt /tmp/ccp16-return-review/composed-order.mac.txt
```

Requires Python 3 and Git, with release commit 6398a999e5fade09dd5a44f167126935dc84f333 and Phase C commit 90c1d1b857417790bfaaf1d4990ba46bed63d595 present. No assembler, emulator, firmware, kit disk or product build is used. The collector refuses changed reviewed sources. On a later implementation branch, retain this snapshot as history and create a new comparison rather than changing the reference silently.

The source list includes profile patch targets and reviewed runtime, source-generator and lifecycle-hook files. The tool verifies their equality between released 1.5 and Phase C, applies the actual association staging patch to temporary copies, and calls the existing pure module-kernel source generator. It checks ordering in the resulting console/load/module warm fragments. It does not apply all downstream includes, platform adaptations, MMS installation or binary packing. The composed excerpt is intermediate source, not a final assembled image.

The CSV line endpoints are exclusive and refer to the unpatched repository source at the pinned revision. The source hashes bind those observations. The profile checks reread Phase C's published eight-row budget table; they do not remeasure images or establish runtime capacity. Assertions are not used, so the collector's checks remain active under optimized Python.

See [the architecture study](../../../docs/engineering/2026-12-31-banked16-execution-return.md) for proposed contracts and the future guest qualification matrix. This collector cannot prove idempotence, callback safety, interrupt responsiveness, resource fit of a new layout, or successful recovery from an actual interruption.
