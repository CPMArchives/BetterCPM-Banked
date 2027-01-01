# Execution and return study evidence

This is **static developer evidence**, collected from released 1.5 source and the Phase C study base. It contains no new guest qualification result.

- `sources.json`: exact reference revisions, counts and hashes of reviewed source inputs.
- `source-review.csv`: reviewed ownership observations with source line spans; endpoints are exclusive. This is a curated dependency register, not a complete call graph.
- `composed-order.mac.txt`: staged association console/load ordering and module-builder warm source before final platform linking. Unresolved symbols and includes deliberately remain visible.

[Reproduction and limits](../../../../tools/audit16/execution/README.md) · [Architecture and future acceptance matrix](../../2026-12-31-banked16-execution-return.md)

The inherited profile checks preserve the published 63/62 KiB budgets, seven RSX slots and fixed MMS ceiling in eight profiles and 20 image records. They do not requalify those images. The separate 1.5.1 correction is not included, and this evidence cannot qualify that correction.
