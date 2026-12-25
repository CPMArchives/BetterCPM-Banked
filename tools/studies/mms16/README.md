# Z80 allocation study with 16-bit unit identifiers

Use disposable emulators only. These hard-coded maps can destroy RAM disk data. Never deploy to live media. No production image or ROM is distributed. See [results](RESULTS.md) and the [earlier harness](../mms128/README.md) for fixture setup and tool versions. Use Python with assertions enabled. Start with a scratch copy of this directory. Set LAB and REPO as in the earlier harness and KIT to an EmulatorKit Git checkout containing b145b9003d94af73f92cca7f73c0ab1c6be6951d. The test used Banked tools at bdb38362 and the factory images identified in INPUTS.sha256.

~~~sh
set -eu
export PYTHONPATH="$REPO/tools"
(cd "$LAB" && shasum -a 256 -c "$OLDPWD/INPUTS.sha256")
bash expand.sh
for m in cp63 rc63; do
  for c in stock budget expanded; do
    python3 -B run.py "$m" "$c" >"boot-$c-$m.txt" 2>&1
  done
done
python3 check.py
~~~

The assembly listing, summary and console capture use .lst, .txt and .log respectively. The fixture modifies a disposable boot image and a guest probe only. XSUB is disabled. Recovery calls the initializer in place. The entire resident cost includes jumps, fixed state and an unsupported XSUB response. cpmsim copies 30 bytes into existing idle common space at FF4Fh. The kernel must own this area exclusively with interrupts off. RC2014 executes above the remapped lower 16 KiB. The guest probe and its buffer are transient.

## Maps

Each metadata plane uses a separate bank or page even when partly empty. Five bytes per possible start cover occupancy/head owner, two-byte run length and two-byte next run. Free is zero. Interior units use 80h and secondary starts use 01h. Only the head carries ownership. FFFFh terminates a chain. Allocation counts first, prefers one contiguous run, and falls back to ascending fragments. This representation replaces the earlier bitmap. Occupancy is cleared at initialization. The other planes are consulted only for active starts. At 16,384 units the five planes use 80 KiB of actual fields. Five whole mapping windows are set aside, so additional unused space in those windows is excluded from payload.

| Case | Metadata | Payload | Constraint |
|---|---|---|---|
| cp63 stock | banks 3–7 | 8–9 | Stock simulator. An earlier 16 KiB stride trial starting metadata at 4 reached unallocated bank 12. |
| rc63 stock | pages 34–38 | 39–42 | Stock simulator. Borrows MD0. |
| cp63 budget | banks 12–16 | 17–55 | 56 banks at the 9000h split plus common RAM give 2,044 KiB mapped. |
| rc63 budget | pages 64–68 | 69–158 | ROM pages 0–31. Allow RAM pages 32–159 only. One page unused to keep counts in multiples of 256 units. |
| cp63 expanded | banks 12–16 | 17–80 | Expanded 160-bank simulator. |
| rc63 expanded | pages 64–68 | 69–196 | Expanded eight-bit paging with 4 MiB combined backing. |

The cpmsim mapping uses the low 32 KiB per data bank. RC2014 uses 16 KiB per page. The budget measures guest-addressable memory under the selected split, not emulator heap size. These layouts are examples, not maximum usable capacities. Expanded cpmsim overrides the MMU initialization count. Expanded RC2014 widens the page register and checks the budget ceiling when MMS_LIMIT is set. The unchanged firmware does not discover or manage these extra pages. The kernel accesses them directly. M: stays disabled in every test. No claim of exclusive ownership on stock hardware is made.

## Probe and limits

The six jumps at 5600h through 560Fh retain their order. A is owner 1–127, HL is the 16-bit handle, BC is count or zero-based ordinal, DE is a 128-byte buffer within 9000h–BFFFh. Count and allocation return HL. Carry indicates failure. Private trusted interface only. No generation protection, damaged-chain detection, discovery, dynamic table growth, concurrency or timing qualification.

The guest checks a handle at 0101h, owner and interior rejection, double release, contiguous preference, failed oversize allocation, then writes and reads ordinals 2 and 3 across a forced extent break. It releases all allocations and fills a single full-size object with a distinct two-byte ordinal followed by 126 check bytes per unit. After all writes it verifies all bytes, checks the buffer guard, tests out-of-range I/O, runs BIG.COM, rechecks every unit and releases the object. After cold boot it runs BIG.COM and checks free count. The final count alone does not demonstrate cold clearing of a live allocation.

Negative controls used separate scratch copies. In the cpmsim substitution in size.py insert AND 31 before ADD A,BASE. For RC2014 insert AND 63 before ADD A,BASE in core.mac. Change the initial admtst expectation to MMS FAIL and exit immediately after observing it. Both expanded targets reported MMS FAIL as expected when the second MiB aliased the first.
