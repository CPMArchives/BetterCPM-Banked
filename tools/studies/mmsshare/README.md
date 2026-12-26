# Partial reservation of a service mapping

26 December 2026 · Banked 1.1 · [Empty-pool shortcut](results.txt) · [Scan control](scan.txt) · [Previous private mapping](../mmsrelocate/README.md)

## Result

Option B ran on expanded cpmsim and RC2014 with the unchanged RomWBW 3.6.0 ROM. Eight final disposable boots cover two prediction algorithms, two platforms and synthetic interrupt delivery on and off. Both checkers pass.

|Bytes unless noted|cpmsim|RomWBW|
|---|---:|---:|
|Fixed slot used including scratch|512|499|
|TPA verified twice per boot|64,512|64,512|
|Physical mapping charged to pool|32,768|16,384|
|Pinned in mapping|7,424|7,424|
|Returned to normal allocation|25,344|8,960|
|Returned 128-byte records|198|70|
|Contiguous body growth before next internal boundary, shortcut and IRQ|42|69|
|Helper bytes inside last pinned record|83|91|

## Accounting

Replace the final ordinary payload window in the 8 MiB test pool with the service mapping from the initialization fixture. The displaced extended window is deliberately unused. The private kernel still covers 65,536 logical units. All public payload and dynamic page transfers use the adjusted record path. No emulator change was made. Compared with withholding that entire window on the same finite budget, the returned amounts above are available for ordinary allocations. Compared with the previous experiment that supplied the whole service mapping outside the pool, available capacity drops by 7,424 bytes. The separate 7,268-byte storage area remains subject to its own ownership rules.

Use the compact body starting at 04A3h again. Reserve 0380h–207Fh inclusive, records 7–64 in the mapping. The first bytes round down from 039Ch. The last 128-byte unit holds the new helper. Mark the range in the last bitmap page during initialization, before public use. The prefix 0000h–037Fh and tail starting at 2080h enter the same bitmap as all other free memory. This is the measured layout at record granularity. No claim of a mathematical minimum. Future growth could move the helper or require pinning more records before allocation. The retained cache variant was not rebuilt for this layout.

The fixture charges pinned services alongside fixed bitmap overhead in INFO. Decide whether to distinguish them publicly. From 8,388,608 bytes subtract 8,192 bitmap bytes and 7,424 pinned bytes to obtain 8,372,992 available bytes. The first maximum allocation uses two more records for descriptor and extent pages, giving 8,372,736 bytes. MAXALLOC predicted this and ALLOC succeeded. INFO startup fields are checked by the installer. The Bank 0 slot, 768-byte switcher and 510-byte XSUB placement are unchanged.

## Tests and corrections

The mixed workload uses all 15 services in four RSX configurations. On an initially empty pool the first extent ends just before the service hole. Its new extent page takes the first record after the hole. The first attempt overlooked that placement and expected rejection one record too early. The corrected two-byte MAP across the actual hole fails. The final 256-byte mapping succeeds, writes the last byte and releases through the existing gateway. READ verifies the value. The additional forwarded probe advances TICK to 32. It is separate from the 47 marked calls. The RC mask lookup also required page alignment in the scan control.

SHARE allocates a 128-byte anchor first so the dynamic metadata sits in ordinary memory. With the anchor live, it checks rejection at one byte over remaining capacity, allocates the exact remainder, fills across the gap and copies in both directions between runs or ordinary backing. It rejects an overrun at the object end. It then writes a distinct pattern per shared record, reads every byte through MMS and releases both objects. AUDIT checks the two physical runs independently after release and checks all 7,268 old storage bytes. This relies on the fixture retaining released contents. The inherited WIDE pass separately checks 1,748,576 bytes, overlaps and invalid requests. The three existing cpmsim snapshot differences remain. RC has none.

## Performance

Interrupt-enabled guest T-states. The previous B control uses a larger pool and a different maximum size. The MiB operations are the same ordinary-backed workloads. They measure the routing cost rather than throughput of the small shared runs.

|Measurement|cpmsim|RomWBW|
|---|---:|---:|
|Empty MAXALLOC, full scan|1,232,405|1,154,940|
|Empty MAXALLOC, shortcut|10,681|10,886|
|MiB FILL, previous B|55,043,973|44,832,286|
|MiB FILL, shared|55,531,785|45,320,174|
|MiB COPY, previous B|123,268,692|102,927,881|
|MiB COPY, shared|124,244,392|103,903,581|

The reserved hole defeats the earlier free-tail shortcut. With FREEU equal to initial free capacity, two runs are known and one extent page covers them. Debit the normal pages and avoid scanning. This relies on accurate counters and this fixed geometry. General fragmented prediction, interrupt latency under other loads and production handlers need separate qualification. The largest sampled WIDE mask intervals stayed at 3,676 and 3,245 T-states.

## Limits

The allocator controls ownership. Direct MAP exposes the entire physical window, including live MMS bytes. Only the returned span is valid for the caller. Arbitrary writes outside it could damage MMS. No hardware protection or new application restrictions were tested. The trial assumes a known slot, cooperative clients, a transient initializer after boot and the parent synthetic memory extensions. It does not establish a stock 512 KiB grant, physical hardware support, early cold-boot binding, live storage coexistence, arbitrary reservations or restart safety.

## Reproduce

Use the [parent setup](../mmsrelocate/README.md), assertions enabled, fresh prefixes, default fast variant and no fragmentation instrumentation. From tools/studies run

~~~sh
SCAN=0 LOGS=$SAFE/s6 bash mmsshare/run.sh s6
LOGS=$SAFE/s6 python3 mmsshare/report.py s6
SCAN=1 LOGS=$SAFE/s7 bash mmsshare/run.sh s7
LOGS=$SAFE/s7 python3 mmsshare/report.py s7
~~~

Require PASS from each checker. The launcher alone does not certify the arms.
