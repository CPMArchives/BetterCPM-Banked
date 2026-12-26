# Q9 memory accounting comparison

25 December 2026. Isolated BetterCP/M Banked Z80 study on expanded cpmsim EXX and RC2014 RomWBW. [Measurements and traces](RESULTS.md) · [Seven-byte allocator](../mmsseven/README.md). No public binding or production change.

## Question and alternatives

The tuned allocator already uses eight banked bytes for free units (2), descriptor and extent page counts (1 each), live objects (2) and occupied extent entries (2). The free count also guards admission and bounds searches. Keep the same private output for all four builds. Scan variants reuse these eight bytes as snapshot scratch.

* count maintains all five quantities during mutation. INFO reads them and computes metadata and rounded payload.
* hybrid keeps the free counter for allocation. INFO sums 255 descriptor and 255 extent directory entries and counts nonempty pages. Occupancy bytes remain necessary for placement.
* scan removes all five counter updates. INFO also counts zero bits across all 64 bitmap records, reading the active cache in place and the others through the existing transfer buffer. A failed unit search stops after one turn. This implementation omits the free count admission check. Its slower refusal includes allocator work, not merely the cost of reporting.
* audit maintains all five, saves eight bytes, recomputes and compares all eight on each INFO, failing on disagreement. It is a qualification control. Directory sums are independent of aggregate counters but rely on correct per-page occupancy. No full reconstruction of every chain or arbitrary corruption test.

## Accounting boundary

The experimental backing pool has 65,536 × 128 bytes. A fixed 64 units hold its bitmap. Each live table page consumes another unit even if only one record remains. INFO appends two little-endian words to the private eight-byte reply for total pool metadata and rounded payload units. Payload is derived by subtracting metadata and free units from 65,536 using modular arithmetic. The permanently occupied bitmap keeps each returned quantity below 65,536. This does not select the public Q10 count width.

At 1,024 variable objects the expected split is 60,750 free units, 4,608 payload units and 178 metadata units (64 + 57 + 57). A fragmented fixture needs four descriptor pages and five extent pages. Full occupancy includes one object using 65,470 units and two metadata pages beyond the bitmap. Empty occupancy still consumes 8 KiB. Fixed storage-bank directories (1,536 bytes), buffers, banked code, service scratch and gateway are outside this pool. No separate reservation category in this fixture. Do not interpret the backing pool as installed RAM on a typical board.

## Reproduce

Use disposable copies in tools/studies with the parent expanded emulator instruments, LAB, REPO, KIT, assembler PATH and PYTHONPATH, with assertions enabled. Choose a fresh suffix.

~~~bash
set -e
for v in cp rc; do
  for x in count hybrid scan audit; do
    bash mmsaccount/test.sh "$v" "$x" c
  done
done
python3 mmsaccount/report.py c >mmsaccount/RESULTS.md
~~~

Two installations per build separated by COLD. BIG.COM exercises 64,512 bytes through FCFFh twice per cycle. The fixed stub remains 512 bytes on cpmsim and 492 plus seven scratch on RomWBW. The runner verifies the ROM hash. No extra TPA reservation. Banked code sizes below include the transfer overlay. For cpmsim the helper and padding bring every image to 3,072 bytes.

| Bytes | count | hybrid | scan | audit |
|---|---:|---:|---:|---:|
| cpmsim before padding | 2167 | 2170 | 2211 | 2322 |
| RomWBW | 2168 | 2171 | 2212 | 2323 |

Each cycle checks 22 complete guest snapshots against predetermined counts plus one free and page check after early refusal. Cases include 2,880 mixed objects, capacity at 4,590, a failed fragmented request, 180 survivors, a 37-run transfer, reclamation, exact fit, late rollback and size boundaries. The 1,024 single-unit and variable allocation loops include success checks. The individual releases follow verification of lengths 127, 128, 129, 65535, 65536 and 65537 bytes. Marker pairs 220/221, 226/227, 228/229 isolate INFO after 1,024 mixed allocations, after rollback and when full. Pairs 222/223 time individual FREE. Markers 246–248 and 249–251 time ALLOC and FREEALL.

Markers 224/225 time refusal of 65,473 requested units with only 65,472 free. A static upper bound could reject this particular request too. The measured gap does not establish a lower bound for all counterless algorithms. Even a free count cannot guarantee a fit when tables must expand. The inherited 65,471-unit case passes the raw free count test but fails on metadata and must roll back.

## Interpretation

Prefer maintained counters for routine INFO and admission. They give stable latency and the smallest tested banked image. The hybrid is competitive when mutations greatly outnumber reports. Retain the scan as an optional cross-check during qualification. No policy approval implied.

Serial tests under DI with trusted fixtures. No in-place RESIZE in this parent. Free and allocate do not establish resize correctness. Production qualification still needs reservations, resizing, cache failure and interrupted updates, realistic smaller pools, physical hardware and full integration. Timing excludes user display and uses illustrative cycle conversion.
