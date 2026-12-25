# Q7.7 · Bulk owner cleanup

Compare the per-descriptor DROP loop with a stable, in-place compaction pass. Use the expanded instruments and disposable fixtures of [mmsexit](../mmsexit/README.md), based on [mmsfast](../mmsfast/README.md). See [measurements](RESULTS.md). No distributed kernel, firmware or production media edits.

From a fresh tools/studies copy, with the parent LAB environment and Python assertions enabled, run

~~~bash
for v in cp rc; do
  for variant in control bulk; do
    bash mmsbulkfree/test.sh "$v" "$variant"
  done
done
~~~

## Algorithm and limits

Each live extent carries the stable descriptor slot (1–255) instead of the common private value 127. Allocation records the slot before obtaining space. Access, resize including the temporary replacement, release and rollback use that same slot with the original physical key. The public serial, descriptor owner and reservation bit remain distinct. A transfer leaves the slot unchanged. Old and new kernels must not share a live table.

Under DI, the service borrows the temporary KI call to read the kernel LIMIT and later store the packed end. Its three-byte CALL becomes an absolute word load and then a store. The existing workspace restore discards those changes. The addresses are pinned to this experiment and checked against the assembler listings. A durable implementation should derive them from the build or provide an explicit private interface.

HL advances seven bytes per record. DE advances only for a survivor. The destination never overtakes the source and stable order preserves physical keys and lookup order. Each extent resolves its descriptor through PTR. Only after scanning all extents does the owner scan clear descriptors and call TRIM once. No payload moves. Real cost includes one traversal of extents, one of active descriptor capacity and a trailing trim. Even a zero-match call currently copies retained records onto themselves.

This assumes a valid serialized table. It does not validate every internal link, recover interrupted compaction or prove a hard latency limit. Timing excludes wait states, actual hardware and firmware delays. It does not make a lost PC, arbitrary JP 0, or an untrusted exit vector recoverable. The session identity is still a fixture and XSUB is still displaced.

## Controls

Both builds apply identical recovery instrumentation changes to the parent. Replace its depth sampler with a sentinel at the base of the borrowed stack, omit its inline workspace comparison, and use the fixed HISTORY address directly. Normal guest clients still check the workspace on return. Do not infer a new stack high-water measurement or bytewise post-abort workspace verification. The matched control retains per-object release. The bulk build also removes a redundant constant selection, consumes padding and repositions the cpmsim helper. The two NOPs retain kernel offsets. ROM and 63K COM checks use the parent harness.

The return case releases two objects out of four. The direct BIOS exit with SP=8 releases 253 out of 255. Both leave two unrelated objects. An independent program checks stale handles and surviving data. Between boots COLD reinstalls the fixture. The additional verifier forces a 256-byte object into two holes with another owner's reservation between them. After ownership transfer, cleaning the former owner must preserve all 256 bytes. Transfer back and cleanup must leave the reservation and large guard object queryable. Resize, normal FREE and full 8 MiB allocation check reuse. The final independent service timings use 255 occupied slots (one owner 1, 254 owner 2) and clean owners 3, 1 and 2 in sequence. The last handle remains queryable through the first two calls and fails after the third. A full-pool allocation checks reclamation. The tests check capacity, not all 8 MiB of content.
