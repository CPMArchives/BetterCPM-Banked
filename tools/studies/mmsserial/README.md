# MMS Q7.6 · How long can a saved handle remain valid?

[Guest results and traces](RESULTS.md) · [Previous retirement experiment](../mmsretire/README.md)

A global serial with a hard stop prevents handle reuse for one uninterrupted MMS installation. Its cost is an eventual system-wide refusal to issue new handles. A counter reset on owner exit allows an old reference to modify the next invocation's data. Both findings apply to the isolated implementations below. Production policy remains open.

## What fits

| Variant | Serial scope | Successful issues per scope | Descriptor bytes | Peak objects | Bank bytes cp / rc |
|---|---|---:|---:|---:|---:|
| F | Single owner invocation | 65,535 | 8 | 236 | 1,877 / 1,837 |
| G24 | Installation | 16,777,215 | 9 | 238 | 1,854 / 1,814 |
| G (32-bit) | Installation | 4,294,967,295 | 10 | 224 | 1,877 / 1,829 |

All fit the 2,048-byte service region. The fixed portion occupies 512 bytes on cpmsim EXX and 492 plus seven scratch bytes on RC2014 RomWBW. The original XSUB allocation remains displaced. BIG exercised 0100h through FCFFh inclusive, 64,512 bytes. Both profiles use expanded emulated memory.

The shared table has 3,808 bytes. F spends 254 on 127 counters. At width 32 the remaining space fits 471, 502 and 498 seven-byte extents respectively. The former layout allowed 512. Peak counts assume one extent per object and were tested through the first refusal. More fragmentation can lower those counts. Keeping 255 single-extent objects needs 271, 272 or 527 extra bytes respectively with these layouts.

## Implementation and observations

The private request uses AA30h and AA34h for little-endian serials and returns the new serial at AA38h. A linear search matches owner and serial to a private slot. The low serial byte occupies descriptor offset 1 and remaining bytes start at offset 7. The caller supplies the owner in this harness. F numbers can coincide across owners. No authority check for a real caller is implied.

On both guests each normal cycle filled the table, ran BIG and disk commands, checked the first byte was still 45, transferred out and back, rejected the original reference, then recovered enough space to allocate and query an 8 MiB object. This checks allocation capacity only. Each cycle then ran 65,535 ALLOC/FREE pairs under owner 20. The second cycle used a fresh installation after COLD.

* F verified every successive serial. Ordinary FREEALL left the counter exhausted. Owner 21 could still allocate and a failed transfer into 20 left the source usable. Private operation 14 simulated exit by cleaning up and resetting owner 20. On reuse, a saved serial 1 changed the replacement byte from 33 to 77. The test required this failure to be reproduced.
* G24 and G32 crossed the low-word rollover and rejected the stale FILL. The current byte remained 33. Separate builds initialized the counter two below its maximum. ALLOC took the penultimate value and TRANSFER took the last. The old reference failed under the recipient. Further TRANSFER, ALLOC and RESERVE failed. QUERY and FREE still worked. Even with all 65,536 units free, ALLOC failed.
* At ten issues per second G24 lasts about 19.4 days and G32 about 13.6 years. These are arithmetic examples. Neither workload frequency nor billions of calls were measured. Reinitialization can repeat a number. Any reference surviving that event needs a defined invalidation rule.
* Last-slot QUERY cost about 4.6 to 4.9 times first-slot QUERY. Last positions differ, so these timings do not establish a width advantage. Churn loops also differ in their validation code.

This trial leaves production boot, ownership authentication, mapping, DMA, arbitrary fragmentation, all-service regression and physical board qualification open. A possible follow-up is to test storage for 255 objects and measure lookup at equal occupancy before selecting an ABI.

## Reproduction

Use a disposable studies tree and the expanded emulator, environment and synthetic media setup in [mmsretire](../mmsretire/README.md), including its media.py and the Standalone ROM boot fixture. Use GNU cp for sparse image copies. Start in tools/studies with no trial directories. Keep Python assertions enabled.

~~~bash
set -eu
for m in F G24 G; do
  cp -r mmsserial "trial$m"
  (
    cd "trial$m"
    for v in cp rc; do
      bash run.sh "$v" "$m"
      if [ "$m" != F ]; then bash edge.sh "$v" "$m"; fi
    done
  )
done
cd mmsserial
python3 report.py >reproduced.md
~~~

The generator adapts the mmstags E fixture. Inherited comments about seven-byte object strides refer to the original template. The generated stride and address calculations in serial.py determine the tested layout. The runner's command names refer to replacement test clients. The report checks guest output and repeated timings before printing the runner summaries and traces.
