# Q6 · indirect service calls and temporary mapping

[Specification candidate](../../../specifications/MMS-Q6-ACCESS.md) · [Execution evidence](RESULTS.md)

## Method

Run the same client workload against the [eight-byte EXX gateway](../mmsexx/README.md) without a DMA device, the [direct record DMA variant](../mmsdma/README.md) on the [bulk-capable emulator](../mmsbankdma/README.md), and [RomWBW mapped LDIR](../mmsgateway/README.md). The harness chooses the paired image before launch. It compares the two cpmsim application listings after removing assembler time headers. It does not test an automatic probe or an unexpanded simulator. The direct DMA variant uses no artificial wait and no task-image commands.

Each primary profile runs two cycles with COLD and reinstallation. The tests include service regression, live allocations, BIG, storage activity, a 512-region probe, caller sentinels and workspace restoration. A separate deliberate 4 MiB alias must fail the region probe. The RC2014 harness checks its ROM digest. Both platforms use expanded emulator mappings.

## Access experiment

1. After releasing the full pool, allocate 4096 bytes for owner 1, followed by 128 bytes for owner 2. Fill the objects with 5Ah and A7h respectively. Owner 1 must fail to read and write the second object and to cross its own boundary. Check the destination sentinel and reject unassigned opcodes 12 and 255.
2. Time one READ of the first object plus a byte-by-byte comparison in common memory. Then time a privileged test routine relocated to C000h. It maps physical page zero of the expanded pool, compares the same 4096 bytes, records the next byte, restores the application page and returns. Both intervals include calls and exclude 18 T-states for marker instructions. The loops differ slightly in control flow. The raw path assumes known placement and omits handle resolution, validation, lease management and code relocation. It is an optimistic comparison for a contiguous scan, not an application mapping API benchmark.
3. Require the comparison to see 5Ah at every address including 0005h and 0100h and the neighbor's A7h at 1000h. Require F3h back at the client entry after restoration and verify the neighbor by a legitimate owner read. This makes displacement and adjacent-object exposure observable without executing displaced code. It does not establish that a caller-provided owner ID is trustworthy.
4. Force a fragmented allocation by leaving only the first and last 128-byte units available. Write and read one 256-byte pattern through the service and check the intervening allocation's first record. Coalescing these two units as a contiguous range would overwrite the guard.
5. For the fault variant, inject a rejection before the second record of a 384-byte DMA write. Require carry, one completed command, one rejection, no third command and subsequent successful readback of the changed 128-byte prefix and original 256-byte suffix. The instrumented binary is used only for this test. A nontransactional transfer may leave partial data. This is not exhaustive fault coverage.

## Interpretation

Raw access saves the initial copy on this workload. Repeated operations on a resident caller buffer can amortize a READ. Bank-sized windows also expose unrelated allocations in a shared pool. The proposed portable service interface preserves placement freedom. Raw guest I/O remains possible on these machines. Application isolation would require additional enforcement.

The measurements cover the test client window B000h–BFFFh with a common stack, interrupts disabled and exclusive workspace access. The raw probe is deliberately separate from the production candidate. The fixed and storage columns refer to different banks. The RC fixed number includes seven scratch bytes. The overlays occupy borrowed space inside the existing upper region.

## Reproduce

In a clean scratch copy of the studies tree prepare the mmsreside instrumented cpplus and rcplus and the mmsbankdma expanded cpplus with its patched runtime. Retain LAB, PYTHONPATH and other prerequisites from those studies. Run bash test.sh in this directory with Python assertions enabled. The script creates fresh subdirectories and a separate fault emulator. It uses only disposable media. Run python3 report.py to recheck the resulting files. Boot timing and simulator hashes can vary.
