# Q7.6 · G32 capacity and lookup

[Raw runs and timings](RESULTS.md) · [Parent experiment](../mmsserial/README.md)

These isolated Banked 1.1 profiles use expanded cpmsim EXX and RC2014 RomWBW. Each kept the 512-byte fixed limit, including seven scratch bytes for RC, and executed BIG through FCFFh. The 8 MiB check allocates and queries one object after cleanup. It does not verify every payload byte. XSUB remains displaced.

## Designs

* control uses the original 10-byte G32 descriptor. Its 3,808-byte shared arena holds 224 objects with one seven-byte extent each. No spare extent remains at capacity. A replacement resize failed here as expected once the test was corrected to allow for that cost. Releasing a different object made room to retry. An intermediate harness also needed to reselect the intended handle after freeing the other object.
* fast adapts an unfinished experimental layout. Using the descriptor address as a private extent key frees two bytes per descriptor. A temporary key at address plus one permits replacement resize followed by retagging. The table also uses 1EE0h–1EFFh. At 255 objects it has room for 257 extents. Try the low byte as a slot hint, check the full serial and owner, then scan on mismatch. This experiment removes the old position-based extent cache because the key no longer identifies the first physical unit. It changes a Q4 implementation choice for comparison only.
* planes keeps the original allocation kernel and the approved seven-byte descriptor and extent sizes. The most significant serial byte occupies descriptor offset one. Three arrays at 0500h, 0600h and 0700h use the slot as index, spending 765 bytes in a 768-byte region. CPIR scans the first array for a low-byte match. Validate the remaining bytes, live slot and owner, continuing on collision. The shared arena still accommodates 289 extents at 255 objects. The 768 bytes are additional to the service image size. This replaces no application memory. The extra area must be available throughout the installation.

## What the measurements mean

The results table reports elapsed guest T-states with 18 closing marker T-states removed. Loop totals include client overhead. Markers 232–233 time a sweep of the original 224 handles. Markers 234–235 query slot 224 after two transfers. After 65,535 allocation and release pairs, 242–243 time the first 224 shifted serials at each layout's own maximum occupancy. Markers 236–237 cover all live objects and 238–239 time the last. The separate 246–247 interval includes ten checked one-byte READ calls on object 224 at matched occupancy. The smaller fast layout wins the fresh QUERY sweep but loses on repeated reads. Planes reduces the fresh sweep by about 55% and repeated reads by 58–59% versus control. Neither method guarantees constant-time lookup.

Normal runs repeat after COLD, including drive configuration, image mount, copy and erase, saved assignments, stale reference checks, table exhaustion, resize and cleanup. The counter seeds in the separate edge runs test exhaustion without issuing billions of handles. The collision clients exercise handles 1 and 257, reuse of slot 3 with serial 259 and mismatches in higher bytes. User identity remains a trusted test input. Serial uniqueness ends at MMS reinstallation. The experiment leaves DMA, fragmented resize, MAP regression, worst-case collisions, production boot integration, interrupts and hardware qualification open.

The trace columns are marker, elapsed T-states, reads, writes, lowest and highest observed storage-bank address. Initial ROM boot before marker 204 touched 0500h–07FFh (8,089 reads and 999 writes). No competing accesses appeared between clients in monitored paths ending at 201. This is evidence for a post-boot handoff only. It cannot establish ownership across all drivers and recovery paths.

## Reproduce

Follow mmsserial and mmsretire setup on disposable media. For this study change the mmsreside watch.c lower and upper bounds from 2048 and 4096 to 1280 and 2048 before applying the instrumentation to each emulator. Rebuild both expanded binaries. Use the same environment and fixtures as the parent. From a clean tools/studies copy, run the following with assertions enabled.

~~~bash
bash mmsfast/run.sh > comparison.md
~~~

Each trial generates a fresh guest once. The assembler writes listings and expanded sources into that directory. Use fresh directories for repeats. The report checks log markers, TPA, room, repeated timings and intervening monitored accesses. Guest timings can be reproduced independently of boot wall time.
