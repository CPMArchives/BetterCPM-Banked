# Q5 private Z80 service library

[Results](RESULTS.md) · [Assembly](services.mac) · [Guest checks](suite.py) · [Q4 allocator](../mmscompare/README.md)

This is a callable prototype for trusted Z80 clients in the same address space. The harness links it into a disposable COM and enters Bank 0 with interrupts disabled. Code and state sit in the transient area beginning just above 9000h. No production loader, public BDOS call, task lifetime guarantee or ROM modification is included. The test replaces XSUB and four file blocks on temporary copies only. Never deploy the test media.

## Private contract

Include services.mac in the assembly and zero the 256-byte TABLE once before first use with an empty kernel pool. Keep the module live until all its objects are released. Supply a valid stack, the kernel mapping used by the Q4 probes and exclusive access. Registers are volatile. Carry signals failure. Words and 24-bit integers are little-endian. OWNER must be 1 through 127. Numbered handles are local slots 1 through 32. There is no generation field or protection against a caller changing the argument cells. The internal kernel owner 127 must be exclusive to the library.

| Entry | Inputs and results |
|---|---|
| ALLOC | SIZE in bytes from 1 through 8,388,608. A returns a slot. New contents are unspecified. |
| FREE | A identifies an owned object or reservation to release. |
| QUERY | A selects a slot. IX points to its descriptor for immediate read-only use. Offsets 0, 1, 2, 4 and 7 hold owner, held flag, private two-byte kernel handle, exact three-byte length and padding. |
| INFO | AVAIL contains a three-byte free unit count. Multiply by 128 for bytes. A and VACANT give unused service slots. Neither guarantees an allocation. |
| READ, WRITE | OBJECT, OFFSET, LENGTH and BUF. Transfer between the object and caller-owned B000h through BFFFh. This narrower test window keeps the module and stack clear. |
| FILL | OBJECT, OFFSET, LENGTH and VALUE. Only the requested bytes change. |
| COPY | OBJECT and OFFSET to DEST and TOFF for LENGTH. Both must be active and owned. Overlap has memmove semantics. |
| RESIZE | A and SIZE. Retains the slot and the common prefix. Requires free space and extent records for a replacement, even to shrink. Newly visible bytes are unspecified. |
| RESERVE | Like ALLOC with immediate capacity charge and blocked data access. Does not guarantee bank alignment or a contiguous physical run. |
| TRANSFER | A and NEWHO. Change logical owner and clear the held flag. Same-owner transfer activates a reservation. |
| FREEALL | Release this owner's active and held slots. Stops on first unexpected kernel failure. |

OFFSET and TOFF are 24-bit byte offsets. LENGTH ranges from 0 through 65,535. Zero means no bytes after validation. End offsets may equal the exact length. Larger operations require multiple calls. The module checks ranges before writing. An unexpected kernel error in a multi-unit transfer can still leave partial results. Unaligned writes use read-modify-write. This design prioritizes correctness over throughput. Real clients must address data clearing on reuse, long interrupt-off intervals and the cost of repeated bank transfers.

## Accounting and checks

The library occupies 894 bytes of instructions plus 39 bytes of arguments and state, 256 bytes of staging and 256 bytes of descriptors. Total 1,445 bytes beyond Q4, excluding caller buffer, stack and test harness. The experimental 32-slot limit is independent of the 512-extent ceiling. BIG runs after cleanup, when the library can be overwritten. Its success establishes the full transient capacity between runs. A permanent placement preserving that capacity has yet to be demonstrated.

The suite checks exact length and owner metadata, a 400-byte transfer at offset 65,533, guards, overlap in both directions, cross-object copy, maximum-length overlapping copy, invalid buffers and ranges, growth, shrink, a failed resize with data verification, reservations, reassignment, cleanup isolation, slot exhaustion, and the last byte of a full 8 MiB allocation. The initial extended test left an invalid BUF from a preceding negative test. Resetting that test input before the next READ corrected the harness. The suite repeats after STAT MEM and BIG. Each run starts a fresh library instance.

## Reproduce

In a disposable copy of the studies tree follow the mmsaudit prerequisites and build its instrumented emulators. Set LAB and PYTHONPATH as in that study. Use Python with assertions enabled and the same Z80 assembler.

~~~sh
set -eu
cd mmsservices
cp ../mmscompare/core.mac ../mmscompare/size.py .
ln -s ../mmsaudit/cpplus
ln -s ../mmsaudit/rcplus
python3 suite.py
for m in cp63 rc63; do
  python3 -B run.py "$m" >"$m.txt" 2>&1
done
python3 check.py
~~~
