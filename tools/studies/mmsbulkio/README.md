# Bulk COPY and FILL on the direct Option D interface

26 December 2026 · [Comparison](comparison.txt) · [Parent](../mmscounts/results.txt) · [Full records](full.txt) · [With cache](cache.txt)

## Findings

All three versions passed the expanded cpmsim and RC2014 RomWBW 3.6.0 workloads on temporary Banked 1.1 media. The control reuses the checked w3 outputs of the [wide-count study](../mmscounts/README.md) at dea5f6827a62246aeba3a31b4d86d6c52a5c63ce. Both experimental builds and all six fragmented controls ran afresh. The checker verifies identical mixed sources and wide, wrapper and forwarding clients within each platform and delivery mode. All timings include the same measurement brackets. Values below use synthetic interrupt delivery.

|Version|cpmsim FILL / COPY, T-states per MiB|RomWBW FILL / COPY|Contiguous bytes left cp / RC|
|---|---|---|---|
|Parent|125755201 / 211595068|105339966 / 181025829|122 / 149|
|Full records|55043973 / 123268692|44832286 / 102927881|72 / 99|
|Full records and cache|47654743 / 108531481|37443056 / 88190670|6 / 33|

Both variants retain the 512 / 499 fixed bytes, 768-byte switcher, separate 510-byte XSUB and 64,512-byte TPA checks. The cache also uses eight bytes of previously unused prefix padding (zero and five left). Its six temporary bytes borrow SRUNS only during serialized transfers. The initial cache exceeded the cpmsim helper boundary by nine bytes and crossed the RomWBW mask table page limit. Moving reset to the prefix and shortening branches, address increment and eligibility checks restored fit. The optional fragmentation marker has separate costs excluded from those margins.

## Method and limits

The baseline reads destinations before complete overwrites, repeatedly generates the fill pattern and copies data through two temporary areas. The full-record path builds the pattern once in the existing 1D80h buffer. For complete aligned 128-byte pieces it uses that buffer directly for the COPY source and destination and for FILL writes. Partial writes retain read-modify-write. The original overlap direction, range checks and backend calls are unchanged. Short operations still pay setup costs. In particular the 17-byte fill crossing a boundary took 7.66% and 9.07% longer. Two unaligned 131073-byte overlap cases were slightly slower. The full-record variant is the recommended integration candidate given the margin.

The additional cache remembers the last physical unit and a conservative count of following units per forward stream. The resolver's NEED is the index from the end of the current extent. Its low byte cannot exceed the true number of forward steps. Truncation can trigger an early rescan. Reset at ordinary I/O initialization and COPY or RESIZE loop entry. Unaligned starts and backward moves use ordinary resolution. Keep the two directions separate. This relies on immutable extent placement during a call. The cache saves more time on aligned long transfers, but the 131073-byte backward case slowed by 1.06% and 1.27% versus the parent. An arbitrary-length bank operation or new emulator facility was not needed or benchmarked.

Each normal arm runs the parent 15 services, malformed requests, mapped release, RSX controls, overlap, 32-bit count and 1748576-byte comparison. Three cpmsim snapshot differences remain and none appeared on RomWBW. In the normal IRQ runs the longest sampled masks stayed at 3676 / 3245 T-states. Maximum observed acknowledgment delays for parent, full and cache were 3720 / 140, 3720 / 282 and 3720 / 279 respectively. The monitor requests every 8192 T-states. Results cover the parent private IM 2 test handler only. The differing arrival phases preclude a hard latency bound. Real drivers, NMI, physical machines and production interrupt entry remain open.

The extra guest frees a 49280-byte allocation before a live 384-byte guard and allocates 140000 bytes. It compares 700000 bytes over five checkpoints plus the full guard. Marker 206 witnesses following another extent link. Across the marked wide workload, including readbacks, link traversals fell from 8880 to 4327 on both platforms. This separate instrumented run includes marker overhead. Its numbers are excluded from the throughput comparison. The additional NOP and RomWBW padding maintain the mask table placement. A single fragmented layout does not qualify all patterns.

## Reproduction

Use a fresh [parent setup](../mmscounts/README.md) including widebin, assertions enabled and its w3 controls. From tools/studies run

~~~sh
set -eu
for pair in fast:bu0 cache:bu4; do
  export VARIANT=${pair%:*}
  tag=${pair#*:}
  export LOGS="$LAB/$tag"
  bash mmsbulkio/run.sh "$tag"
  python3 mmscounts/report.py "$tag"
done
for variant in base fast cache; do
  for v in cp rc; do
    prefix=fg
    if [ "$v" = rc ]; then prefix=fh; fi
    N=$prefix$variant${v}irq VARIANT=$variant FRAG=1 bash mmsbulkio/test.sh "$v" irq
  done
done
python3 mmsbulkio/compare.py
~~~

Require PASS from each report. The baseline report must also pass. The generated listings, event streams and logs remain under the integrate directories. Console hashes can match despite different internal timing.
