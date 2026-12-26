# Q10.4 · Direct processing versus translation

26 December 2026. [High payloads](results1.txt) · [Low payloads](results2.txt) · [Z80 generator](build.py) · [Client checks](guards.py)

The [Option D trial](../mmsformat/README.md) is the translation control. Each arm rebuilds the same disposable images and guests, including the signature and explicit release fixtures. The public block, field widths, operation order and 192-byte I/O workspace stay identical. No production code or ROM changes.

## Implementation

The control uses an operation directory, a field stream, a 60-byte intermediate record and a general result copier. The direct arm validates a 14-byte length table, reads the selected input fields from the application block into the service's existing working variables and writes results directly to the caller's result area. It uses the private boot route separately. No generic record is assembled. Working values are still copied where necessary. COPY exchanges handles and advances offsets, and RESIZE allocates a temporary replacement. Twelve private bytes hold the two handles and a temporary serial. RESIZE redirects issuance to that private destination. A two-byte result pointer and shared helpers also occupy the prefix. No new common entry is required.

The direct code is specific to these trial layouts. A changed layout requires auditing the parser, upper-byte checks, pointer advancement and writeback sites. In particular direct output relies on finishing validation before writing results. A general translation layer could accommodate alternative layouts more easily and stage results until success.

## Budget and timing

|Profile|Translation end / free|Direct end / free|Prefix padding before / after|
|---|---|---|---|
|cpmsim|1587h / 49|1507h / 177|20 / 8|
|RC2014 RomWBW|15B4h / 76|1534h / 204|25 / 13|

Ends are exclusive. The next boundaries are 15B8h and 1600h. Direct recovers 128 contiguous bytes and consumes 12 more previously padded bytes in the separate 039Ch–03FFh reservation. Net occupied-byte reduction is 116. No bank is released. Fixed usage remains 512 and 492 plus 7 scratch, respectively. The 768-byte switcher, 510-byte XSUB and 64,512-byte BIG tests were retained. The first direct build saved 101 contiguous bytes. Sharing three-byte loads and avoiding a second fetch of the selector improved that result.

|47 attempts without RSX, T-states|Translation|Direct|
|---|---:|---:|
|cpmsim high|15,834,747|15,765,428|
|cpmsim low|15,896,163|15,826,844|
|RomWBW high|15,425,536|15,356,217|
|RomWBW low|15,491,812|15,422,493|

The 69,319 T-state difference held for all 16 paired phases, including the synthetic preserving forwarder. Measurements include setup after the start marker but exclude block construction and comparison. Each service total includes its particular success and rejection mix. The small aggregate improvement reflects ALLOC and FREE dominating these traces. No wall-clock or hardware claim.

## Controls and limits

Each report requires identical paired mixed and high sources, forwarding client binaries and wrapper binaries. Every phase checks 46 input snapshots including four MAP attempts and the invalid selector. UNMAP has no block. The ordinary comparison covers the header and inputs up to the first output, excluding scratch. MAP checks its first 12 bytes. The caller also checks adjacent sentinels. These checks establish equality at return, not continuous immutability. Each guest repeats 33 malformed probes, mapped refusals, double release checks, RSX installation and unload, and BIG twice. The original uninstrumented control reported four cpmsim snapshot locations. Both instrumented arms showed FED6h, FF0Bh and FF4Bh, with FF4Ch absent. This depends on the guest layout and does not establish a fix. No RomWBW differences were observed.

Parent limits still apply. The owner byte at B820h is a fixture, not trusted identity. COPY and FILL reject counts above 65535. INFO retains experimental packing. Interrupts, reentrancy, arbitrary placement, late faults and physical hardware remain unqualified. Both arms use the expanded study emulators.

## Repeat

Follow the parent setup. From tools/studies with assertions enabled and fresh disposable media run

~~~sh
set -eu
for k in 1 2; do
  export LOGS="$LAB/d$k"
  LOW=$((k-1)) bash mmsdirect/run.sh d$k
  python3 mmsdirect/report.py d$k
done
~~~

Require PASS from both reports. Inspect the generated resident listings at the padding directive before 0400h and the reported end before prep. The generated guest sources, binaries, transcripts and traces remain in the corresponding integrate-d directories.
