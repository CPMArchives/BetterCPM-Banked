# Packed extent table on the expanded Z80 fixtures

This isolated test supersedes the source model for qualification. It uses the [8 MiB harness and hardware assumptions](../mms8m/README.md). No stock hardware or production claim is implied. Never boot these raw paging experiments on live media.

Each occupied run costs seven bytes for start, length, handle and owner. A sorted list implies free gaps. The list at offset zero in selector 64 has 256 slots, or 1,792 bytes. It replaces 320 KiB of fields across 20 selectors. The experiment reserves the selector, so the remaining space in that bank does not automatically return to the pool. No dynamic growth. Each additional fragment consumes a slot. The 257th run can fail with only 32 KiB in use. In ascending gap order, even a request that could fit a later contiguous region can consume several records. Insertion, deletion and lookup costs depend on occupancy.

The earlier source model checked the free count at capacity but did not attempt another allocation immediately after one allocation occupied the entire pool. In that case zero encodes a span of 65,536 and adding zero to the base address zero does not set carry. The initial assembled version failed the guest test. The corrected gap walk stops on a zero end address, including a nonzero span ending exactly at the limit. To reproduce the failure in a separate scratch copy, replace the LD A,H and OR L just after the wraparound comment with no instructions and use JP NC,GAP instead of JP NZ,GAP. Run the single cp63 case and expect the second MMS probe to fail.

The corrected cpmsim version uses 22 bytes of gateway code and seven bytes of scratch within the existing 30-byte window at FF4Fh. The RC2014 variant uses seven additional bytes of slot scratch at 57F9h. XSUB remains unavailable. Private kernel only, interrupts disabled. No latency, stale-handle or concurrent use qualification.

## Reproduction

Follow the linked 8 MiB setup in a disposable directory. Keep its expand.sh and INPUTS.sha256. Use this directory's core.mac, test.mac, size.py, run.py and check.py in place of the previous files. Run the same six commands and check.py with Python assertions enabled. The corrected runs use the expanded binaries recorded in the [results](RESULTS.md).

The edge probe fills 256 slots and rejects a 257th request. It frees the first record, checks that a two-run request fails when only one slot remains, verifies the free count, reuses the slot and releases every object by owner and handle. It then checks the final unit and a two-run allocation spanning both ends of the pool. The payload tests include a one-unit over-allocation probe, full write and readback, BIG.COM, another full verification, release and cold boot. The deliberate alias controls mirror the upper 4 MiB. No disk formatter or RAM drive was tested.
