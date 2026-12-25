# Largest new allocation under the current MMS policy

25 December 2026. Isolated Z80 study, BetterCP/M Banked on expanded cpmsim EXX and RC2014 RomWBW. [Measurements and trace evidence](RESULTS.md) · [Accounting baseline](../mmsaccount/README.md). Private interface only.

## Meaning

For an eligible caller in the current serialized state, return the largest positive byte count the next ordinary ALLOC could grant, or zero if none. Assume valid tables, working I/O and no intervening change. This result follows the existing first-fit traversal. An alternative placement strategy might do better. It gives no reservation, mapping promise, resize result or hardware guarantee. The experimental output uses three little-endian bytes at AVAIL. Bitmap read errors return carry. G32 exhaustion yields zero. The public interface and failure reasons remain open.

## Mechanism

1. Check serial issuance, free units and the first eligible descriptor page according to the allocator hint. An absent page consumes the first free unit. A full directory prevents allocation.
2. Traverse free runs in allocation order. The allocator advances its cursor past consumed units and lowers it on release. No free unit should precede that cursor. Read the active bitmap record directly and use the existing transfer buffer and RREC for other records. The call never invokes ALLOC, FREE, a page writer or the serial issuer. It uses seven private state bytes in the bank, the ordinary gateway and scratch. The calculation assumes exclusive access to that scratch.
3. On entering a run reserve the next extent slot virtually in directory order. A new extent page reduces the payload budget by one unit. The allocator takes that unit **after** the run, so skip the next free unit after the boundary. If no later unit exists, shorten the final run by one. A final one-unit run can consequently contribute zero. When no extent slot remains, return the payload already covered. This explicitly models placement of metadata among holes.
4. Convert units to bytes by multiplying by 128. For this profile at most 65,470 payload units can fit in one object from empty. No partial final unit can increase the maximum beyond this multiple.

Three builds differ only in shortcuts. The scan version walks the bitmap unless blocked earlier. The suffix version recognizes that all units from the cursor to the end are free when their count equals FREEU. It resolves this case using only the next descriptor and extent slots. The tail version also checks each completed 1,024-unit bitmap page. Unseen free units equal the remaining payload budget minus payload already counted plus any unconsumed metadata charge. If that equals the unvisited address count, the remainder is contiguous. Continuing a run needs no new slot. Starting a run can still require another page. Stop on zero unseen free units too. Revisit this logic if the search order, hints, page placement, or treatment of reserved memory changes.

## Experiments

Three versions × two emulators × two cycles × 15 fixtures give 180 predictions. The guest compares the private result with the fixture boundary, checks the 12-byte accounting snapshot before and after, attempts one byte more and requires refusal, checks accounting again, then allocates the prediction when positive. It checks successful serials and releases the test owner, verifying restoration of the snapshot. This gives 180 refusals and 132 successful boundary grants. The oracle calls occur outside the timed query. These checks are not a bytewise comparison of the entire machine. The initial serial is deliberately advanced so the last successful allocation issues FFFFFFFFh. The final case has free space but no remaining serial. All fixture operations use the isolated private gateway. The first draft used a mixed-size expected count for the all-single-unit directory case. The corrected free count is 65,472 − 4,590 − 510 = 60,372 units.

The model separately enumerates all 12-unit bitmaps, descriptor charges of zero or one, and three two-slot extent pages with all occupancy combinations. The reference tries each positive size through one beyond raw free. The model uses four-unit checkpoints. It checks the algorithm on reduced states without executing Z80 instructions. Neither these checks nor the emulator cases constitute exhaustive verification of the production system.

| Bytes | Accounting baseline | Scan | Suffix | Tail |
|---|---:|---:|---:|---:|
| cpmsim banked bytes before padding | 2167 | 2452 | 2473 | 2520 |
| RomWBW banked bytes | 2168 | 2453 | 2474 | 2521 |

Size includes the transfer overlay. The 353-byte increment for tail includes dispatch and private state. cpmsim pads up to the helper at offset 0BC6h and stays within 3,072 bytes. RomWBW also fits the 3,072-byte reservation. Fixed footprint remains 512 bytes on cpmsim and 492 plus seven scratch on RomWBW. The runner checks the stock ROM hash, the booted 64,512-byte TPA and BIG.COM through FCFFh twice per cycle. COLD separates cycles.

## Reproduction

Use disposable tools/studies copies with the same expanded parent instruments, LAB, REPO, KIT, assembler PATH and PYTHONPATH. Keep Python assertions enabled. Supply a fresh suffix to both commands.

~~~bash
set -e
for v in cp rc; do
  for x in scan suffix tail; do
    bash mmsmax/test.sh "$v" "$x" d
  done
done
python3 mmsmax/report.py d >mmsmax/RESULTS.md
~~~

Recommend an optional exact query using tail, subject to owner review. Routine INFO can stay inexpensive. The longest observed tail times are workload examples, not upper bounds. The lab runs serialized under DI. Long scans may defer interrupts. Separate qualification is needed for latency, smaller or reserved pools, failed reads, interruption, hardware, production integration, public buffers and ABI. No production or firmware changes.
