# Q8 — Metadata cache recovery and controlled termination

25 December 2026. Isolated Z80 study of the [seven-byte tuned prototype](../mmsseven/README.md) on expanded cpmsim EXX and RC2014 RomWBW. [Measurements and traces](RESULTS.md). All mechanisms here are experimental. The record layout is approved separately.

## Policies tested

| Variant | Action at an injected request | Abnormal transfer outcome |
|---|---|---|
| defer | Latch a request, finish the operation, retain live caches | Recipient keeps the object |
| drain | Same, then write descriptor, extent and bitmap state at controlled exit | Recipient keeps the object even after buffer invalidation |
| undo | Immediately leave the service at the injection point and undo precommit metadata | Transfer is canceled. Cleanup releases the object of the terminating owner |
| late | Same journal, interrupt the transfer after commit | Recipient keeps the object even after buffer invalidation |

The first two models require the active operation to be capable of finishing. They handle a pending OS exit. They do not unwind a broken instruction stream. The latter two jump out of the interrupted routine without unwinding its call frames. The ordinary test probes return status to a saved diagnostic continuation. The terminating probes abandon the client, switch to an isolated high stack at D000h, perform owner 1 cleanup, restore switcher workspace and application mapping, then jump through the gate to FD06h. The CCP must accept BIG.COM and the independent verifier. The original transient would report failure if it resumed.

The high stack is a test fixture borrowing transient memory during recovery. It does not reserve application memory across calls or establish a production-safe emergency stack. The trusted owner is fixed by the test and never inferred from damaged client state. This exercises BIOS reentry from the service. It does not install or qualify an asynchronous exit hook on arbitrary applications or the older MAP recovery path.

## What the journal covers

The undo experiment reserves pool records 64–95 after the bitmap. Twelve pages checkpoint the 1536-byte directory. Twenty pages store before-images of outgoing descriptor, extent and bitmap writes, including repeated writes to the same ordinal. An additional 14-byte scalar snapshot and up to 40 bytes of log indices occupy storage-bank scratch at 1E80h and 1EA0h. A 128-byte scratch page at 1F00h stages the old data. Occupancy of this scratch and coexistence with other services must be verified in production. The service stays in its existing 3072-byte banked reservation. The fixed slot remains 512 bytes on cpmsim and 492 plus seven scratch on RC2014. Common entry and overlay remain separate.

The journal checkpoints before the call and flushes metadata before clearing ARMED. A new handle is copied to the reply only after this commit. An interrupted operation replays saved pages in reverse order, restores directory and counter state, resets hints and cached length and reloads the bitmap. G32 can revert to the pre-call serial because tentative results were never issued. A postcommit request retains the result. This conservative experiment checkpoints even read-only normal calls. Payload writes, caller memory and external effects are outside the journal.

Capacity is 65440 free units at initialization versus 65472 without the journal. A 2.75 MiB request crossed the twenty-write limit. The test canceled before the next target write, replayed the journal and checked a surviving allocation. Overflow during exit cleanup would halt this fixture and was not qualified. This is volatile recovery within one live installation. Power loss, state loss at COLD, corrupted journal or directory, faults during recovery, failed reads and failed writeback are outside the guarantee. The code assumes valid backing transfers.

## Fault matrix

The generated service inserts a selector check at specific Z80 boundaries. These are deterministic software injections under DI, not hardware interrupts. Paths that require the original stack up to the selector do not establish recovery from an unusable stack at an arbitrary PC.

| Point | Boundary |
|---|---|
| 1 | Before executing the requested service |
| 2 | Descriptor owner recorded |
| 3 | Bitmap run claimed before remaining count update |
| 4 | Extent linked before dirty marking |
| 5 | Serial copied into descriptor before reply |
| 6 | First DROP in FREEALL |
| 7, 8 | Before and after a journaled target rewrite |
| 9, 10 | After service, then after commit and successful publication |
| 11 | Extent released before descriptor removal |
| 12 | Owner replaced inside TRANSFER before serial issue |
| 13 | Inside the G32 increment loop |
| 14 | Synthetic partial target image, 64 outgoing bytes with 64 old bytes |

Point 14 constructs the mixed page in software after recording the old page. It does not interrupt an actual bank transfer halfway. The guest also aborts FREEALL across two backed pages after a target rewrite, invalidates caches, checks both endpoint handles and live counts and retries. The guard object of owner 2 holds byte 73. A completed transfer must retain byte 91. Tests check keys, selected payload bytes and accounting, not every byte.

At the end of each cycle the negative control allocates a new object then deliberately drops dirty buffers without an exit flush. Both deferred variants must lose this last handle. The drain variant had already passed a separate invalidation after its earlier controlled flush. The journal variants must retain the last handle after discard. No damaged negative-control state is reused. Invalidation keeps the directory and scalar state intact.

## Reproduction

Use disposable tools/studies copies with the parent mmsseven expanded instruments, LAB, REPO, KIT, assembler PATH and PYTHONPATH. Keep Python assertions enabled. No production or ROM edits. The RC runner verifies the ROM hash.

~~~bash
for v in cp rc; do
  for variant in defer drain undo late; do
    bash mmsrecover/test.sh "$v" "$variant"
  done
done
~~~

Two cycles per variant with COLD between. Each cycle exercises BIG.COM through FCFFh twice. Markers 230–232 measure 32 one-record allocations then FREEALL, retaining a guard. Marker 235 confirms the two-page journal case. Injection response markers are 200 plus the ALLOC selector. Markers 233 and 234 follow release and journal-bound checks. Markers 250–251 measure transfer start to just before BIOS reentry. Marker 252 follows post-exit verification. Markers 253 and 254 distinguish retention and expected loss in the final discard probe. The monitor also reports its original client markers 201, 202 and 204. The checker uses the ordered sequence to disambiguate these. Raw elapsed times include probe overhead.
