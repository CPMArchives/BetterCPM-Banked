# Q10 · Wide COPY and FILL

26 December 2026 · [Checked output](results.txt) · [Generator](build.py) · [Guest](guest.mac) · [Reference data](cases.py)

## Scope

The baseline is the [direct Option D study](../mmsdirect/README.md). Both arms boot disposable Banked 1.1 images in expanded cpmsim and RC2014 RomWBW 3.6.0 emulators. The ROM remains unchanged. All service changes are generated in study copies. This establishes feasibility only.

## Counts and direction

The same 15-byte FILL and 22-byte COPY packets carry unsigned little-endian four-byte counts. The fourth byte must be zero because even an empty pool cannot hold 16 MiB. For both endpoints check offset against exact size and subtract the full remaining count from size minus offset before writes. This rejects oversized requests without wrapping or silently processing a smaller prefix. Counts of zero at the exact end are valid. A later device error still has no rollback guarantee.

Use SCALARS+27, the last byte of the existing 28-byte reservation, for bits 16–23. FILL decrements it on low-word borrow. COPY moves it to the existing RESIZE high counter and clears the local chunk high byte. Backward copies add the full count to both offsets before reversing. Source and destination are validated separately. The existing staging loop reads a whole piece of at most 128 bytes before writing it. The direction decision is made once for the entire range. Local READ, WRITE, MAP and internal RESIZE clear the high byte before reuse.

## Workload

In addition to the parent 15-service suite, WIDE.COM executes a script through CALL 5. Python constructs expected bytes with slice-copy semantics and emits comparison runs. The guest reads every byte of a 140,000-byte object at five checkpoints, including after invalid requests. It covers 65,535, 65,536 and 65,537-byte operations, 131,073-byte overlapping moves in both directions, equal offsets and zero-length end cases. Negative probes include one-byte overruns on either COPY endpoint and FILL, 00800000h, 01000000h and FFFFFFFFh counts. It then fills two separate 1 MiB objects with different values, adds three source markers, copies the full MiB once and compares the entire destination. The client verifies 1,748,576 bytes per run. Checkpoints can miss transient changes. These cases do not exhaust all sizes, layouts or failure paths.

## Interrupt method

The disabled control leaves the parent gateway policy intact. The second arm opens maskable interrupts for COPY and FILL from the special test packet page A2h only, after decoding, and closes them on exit. This is a fixture selector, unsuitable as an authorization or production interrupt policy. WIDE installs its own high IM 2 vector and a short AF-preserving acknowledgment routine. It starts in DI, uses a high stack, never reenters MMS and restores I and the lab IM 1 convention before terminal output. No production vector or driver is tested.

The monitor offers a request every 8,192 T-states inside each marked COPY or FILL call. A pending request blocks another offer. The disabled arm measures the blocked interval and does not count queued arrivals. In the enabled arm the checker verifies successive scheduled deadlines, measured through the guest OUT, and no pending request at close. Marker 181 stops new offers immediately after return and the guest briefly opens interrupts to drain any last request. Timings include the gateway and instrumentation. Mask estimates use instruction-boundary sampling, including entry and exit. The largest observed delay is a sample, not a worst-case guarantee. The cpmsim stack-based backend still masks interrupt delivery during the redirected stack interval. NMI, production serial and timer handlers, bank access by handlers, physical hardware and input loss remain open. CPU time for a synchronous call can be long even when interrupts are serviced.

## Build and history

Use the parent setup including the release images, assembler, KIT and ROM. From tools/studies with fresh names and Python assertions enabled run

~~~sh
set -eu
bash mmscounts/make.sh widebin
export LOGS="$LAB/w3"
bash mmscounts/run.sh w3
python3 mmscounts/report.py w3
~~~

Require the final PASS. Each generated directory contains the Z80 listings, transcript, trace and events. An initial harness used an inherited emulator whose I/O monitor assigned unrelated meanings to test markers. Those runs were discarded. The custom monitor is linked explicitly. A preliminary cpmsim run ended with a request pending, prompting the drain check. The first expanded script retained the small object's default comparison extent. The final script explicitly passes the full MiB end and the checker asserts the total number of readback bytes.

The widened build consumes 39 additional contiguous bytes. The optional study interrupt path adds 16. Remaining contiguous space is 138 / 165 bytes with delivery off and 122 / 149 with it enabled, in cpmsim / RomWBW order. The fixed totals remain 512 and 499 (492 plus seven scratch), the switcher 768 and the TPA 64,512. The fixture IM 2 table and handler occupy guest memory only during the test. BIG is a separate full-size application. The inherited owner fixture, snapshot differences, reporting and placement limitations still apply.
