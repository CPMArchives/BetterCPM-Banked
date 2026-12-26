# MMS allocation order and lookup comparison

[Results](RESULTS.md) · [Measured intervals](traces) · [Earlier study](../mmsaudit/README.md)

Four isolated builds use the same compact Z80 implementation. The control retains the original algorithm. The first build adds a contiguous-first pass. The cache build adds a cursor hint. The combined build includes both. No production code or ROM is changed. Use disposable media only. XSUB is disabled, the existing cpmsim gateway is reused and the RC2014 slot includes seven scratch bytes. Both fixtures use the expanded emulator ports.

## How the allocator fits

The combined source is core.mac. Two reverse patches remove features independently. The request remainder lives on the stack. The allocator briefly moves the cursor through AF while reaching the remainder. This depends on preserving all flag bits on the Z80. The owner and handle use one three-byte comparison. The buffer check adds the last byte displacement and checks the 9000h floor and BFFFh ceiling. The private CEILHI value is now an immediate operand in RAM. Only 17h and 1Eh are valid, set on an empty table. The seven-byte record format and table placement are unchanged.

In the contiguous build alternate flags hold the pass state. Carry and zero set mean search only. Carry clear with zero set permits the first partial insertion. Both clear mean a rollback is necessary on failure. Only a complete search with no fit enables splitting. The original fallback and rollback remain available. There is no promised bound on time with interrupts disabled.

MATCH writes the last examined row address into the HINT operand, including during deletion. A subsequent transfer probes that address only if below LIMIT. It uses the row as a starting point only when its physical start equals the requested handle. Because handles equal the first allocated unit and extents are ordered, this cannot skip an earlier fragment of that object. MATCH still rereads the record and checks owner and handle. A miss restarts at 1000h. The 3Eh byte after MISS consumes the PUSH BC opcode as an immediate on first entry, leaving the request ordinal saved exactly once. This caches a location only. A later extent of a fragmented object will generally miss. The code assumes trusted, serialized calls and uncorrupted metadata.

## Workloads

The guest fills 512 single-unit records in stages, repeats the earlier nine measurements at six occupancies and runs BIG with all records live. A byte comparison precedes removal of alternating handles. The timer subtracts 11 T-states per marker and checks adjacent OUT instructions and a 128-byte LDIR. Read-last immediately follows write-last on the same object. Write-last at 512 follows access to the first object and measures a miss. Timings include the call and return. Divide by 7,372 for approximate milliseconds at 7.372 MHz before hardware waits.

The alternating-hole workload leaves 256 isolated holes plus 65,024 contiguous units. First fit uses all holes for 256 units and rolls back at 257. The other policy must return handle 512 for each request, read ordinal 255 of the first, release both and recover all space. The first draft of that probe also expected 512 at the final empty-pool count. It was corrected to require carry and zero before accepting results.

The full-memory regression uses eight owners on all three feature builds and one 65,536-unit object on the combined build. It runs the earlier storage, cold restart, full payload and buffer boundary checks. To force actual fragmented rollback even with contiguous-first enabled, a 256-record ceiling leaves one hole and a 65,280-unit tail with one slot free. Requesting 65,281 units requires two records. The test checks failure, free count and reuse. It also rejects a released FFFFh handle and exercises a successful split across both endpoints. The separate shift probe moves a marked object by deleting and reinserting a preceding record, checks its byte, rejects a wrong owner, releases the object and rejects reads by its former owner after reassignment. Same-owner reuse has no stale-handle protection.

## RC2014 arithmetic finding

The initial compact algorithm used DEC DE, SCF and SBC HL,DE to subtract the span, with zero representing 65,536. The initial RC single-object run failed. In EmulatorKit b145b9003d94af73f92cca7f73c0ab1c6be6951d, libz80/z80.c doAddWord increments a ushort operand for carry before widening. FFFFh therefore becomes zero and loses the borrow. The final RC build restores an explicit zero-span branch and removes an unnecessary call to an empty ENTER in COUNT. The emulator was left unchanged. The cpmsim build retains the compact subtraction. This observation concerns the emulator, without establishing any fault in physical RC2014 hardware.

## Reproduce

Use the previous mmsaudit setup in a fresh scratch copy of the studies tree. Build its instrumented cpplus and rcplus first. Set LAB and PYTHONPATH as in that study and keep assertions enabled. Run bash reproduce.sh from mmscompare. It creates fresh directories, prepares the four variants and the separate shift probe, executes the tests and prints the report. The checked-in traces use the earlier phase format. Reports include console hashes for provenance. Boot counts, compiler hashes and terminal capture hashes can vary.
