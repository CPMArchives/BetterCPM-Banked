# Dynamic seven-byte extent tables

Two isolated Z80 studies extend the [compact experiment](../mmscompact/README.md). Both use the [expanded paging fixtures](../mms8m/README.md), the same ROM and temporary image copies. Never deploy to live media. Both keep the kernel-only calls and disable XSUB. The transfer API now always uses A000h–A07Fh during the probe with interrupts disabled. DE no longer selects a caller buffer. This address is transient application space, not a permanent reservation. A production caller must provide safe access or staging. The private buffer shortcut is not an approved ABI. The cpmsim gateway reuses the previous 30-byte common window. RC2014 charges its 57F9h scratch to the fixed slot.

## Shared arena

[Results](shared/RESULTS.md). Within the 8 MiB arena the final data window also stores metadata, growing from physical offset zero. Reversing the unit order within each window places the highest logical units at its lowest addresses. Table charge in units is 1 + floor(7 × records / 128), with a spare unit at exact multiples. The count reports unused units now, not a guarantee of success. Before insertion the allocator checks the prospective boundary against the highest live end. Freeing records reduces the charge without moving live payload. The 63-page high-byte threshold limits the table to 2,304 records by calculation. No multi-window growth was tested.

The edge probe allocates 300 single-unit objects. The expected free count is 65,219 after charging 17 units. It releases all and checks 65,535 free. A second test fills the arena with 18 runs including a high-end byte marker, opens holes and forces a failed fragmented insertion and rollback. It checks free count, retries a smaller insertion, checks a blocked 19th record, verifies the marker, releases the high object and retries successfully. The guest then reinitializes the table. Full sweeps cover 65,535 units, either one object or seven 1 MiB objects and a final object 128 bytes smaller. Zero-length full-arena encoding is unavailable here.

## Separate metadata window

[Results](separate/RESULTS.md). Selector 64 supplies a separately backed 16 KiB window. LIMIT is the first unused byte. MAXPOS is the highest permitted record start, initially 3FF9h. A trusted client can use the tail while holding exclusive kernel access. It must check LIMIT before lowering MAXPOS and restore it only after releasing the tail. This is an experimental shared-memory contract. No public reservation service, automatic multi-bank extension or discovery is implemented. The upper bound is floor(16384 / 7) = 2,340 records by calculation. The fixture reserves a mapping window, even if only a few records are active.

A test client fills 0200h–3FFFh with a marker. With only 512 bytes allowed, record 74 must fail. The guest checks every protected byte before releasing the tail and retrying. It grows to 300 records and checks LIMIT = 2100, then frees them and checks LIMIT = 0. It also repeats the compact 256-record rollback test under an artificial boundary. Full sweeps cover all 65,536 units as one or eight objects. Deliberate 4 MiB alias controls run only here.

Both probes verify ordinal patterns, run BIG.COM, verify again, free, cold boot, run BIG again and check the free count. No formatted drives, physical boards, timing or concurrency were qualified.

## Reproduce

Use a scratch copy of this directory and the earlier mms8m setup with LAB, REPO, KIT and PYTHONPATH set. Build cpplus and rcplus using the unmodified mms8m/expand.sh in the scratch root. Use assertions. The runner writes each summary, console capture and assembly listing in the selected profile directory.

~~~sh
set -eu
for kind in shared separate; do
  (
    cd "$kind"
    ln -s ../cpplus cpplus
    ln -s ../rcplus rcplus
    cases="single eight"
    if [ "$kind" = separate ]; then cases="$cases alias"; fi
    for m in cp63 rc63; do
      for c in $cases; do
        python3 -B ../run.py "$m" "$c" >"boot-$c-$m.txt" 2>&1
      done
    done
    python3 ../check.py
  )
done
~~~
