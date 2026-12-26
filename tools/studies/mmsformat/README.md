# Q10.4 · Z80 request formats

26 December 2026 · [High payloads](results.txt) · [Low payloads](low.txt) · [Generator](build.py)

Disposable Banked 1.1 cpmsim and RC2014 RomWBW 3.6.0 guests use the expanded emulators and [explicit release study](../mmsrelease/README.md). No production or ROM changes. The harness generates and assembles Z80 clients and a banked decoder. Services run on the guest. Host Python constructs tests and checks traces.

## Trial layout

Both encodings use total length then operation, one byte each. B checks the class length and leaves trailing space unused. D checks the exact service length. A common decoder validates the high request address, selector, length and span, translates inputs into 60 private banked bytes and copies only defined results on success. A 56-byte directory selects shared field sequences. Numeric fields are little-endian. Four-byte handles are opaque. These are separate builds with different expected lengths.

|Operation in test order|Inputs after header|Output after inputs|D|B|
|---|---|---|---:|---:|
|ALLOC|size32|handle|10|64|
|FREE|handle|none|6|64|
|READ and WRITE|handle, offset32, count16, pointer16|scratch at 64–191|192|192|
|FILL|handle, offset32, count32, value8|none|15|64|
|COPY|source and destination handles, respective offsets32, count32|none|22|64|
|QUERY|handle|logical32, rounded32, reservation8|15|64|
|RESIZE|handle, size32|none|10|64|
|RESERVE|size32|handle|10|64|
|TRANSFER|handle, destination owner8|new handle|11|64|
|INFO|none|27 experimental bytes|29|64|
|FREEALL|none|none|2|64|
|MAXALLOC|none|bytes32|6|64|
|MAP|handle, offset32, count16|address16, checked against DE|14|64|
|UNMAP|explicit high gateway|no block|0|0|

The INFO trial retains the parent LIVE record and four accounting results. It does not establish final public reporting offsets. COPY and FILL use 32-bit fields but reject counts above 65535. Sizes and offsets require zero high byte. No silent truncation. The guest supplies test session identity at B820h to simulate owner changes. This is an artificial fixture reservation and unsuitable for production authorization. Multiple public caller classes, arbitrary placement, interrupts, full-width execution and final error codes remain open.

## Measurements

Both variants used 512 fixed bytes on cpmsim and 492 plus 7 scratch on RomWBW. The 768-byte switcher and separate 510-byte XSUB remain. The banked end moved by 361 bytes from the explicit release study to 1587h and 15B4h respectively, leaving 49 and 76 bytes before 15B8h and 1600h. This includes the 60-byte workspace. The earlier prefix was repacked within its existing 100-byte slot. Do not add its unused padding to the contiguous margins. The 1,917-byte instrumented mixed caller was identical in length. The harness reserves scratch and mirrors inputs for verification. A six-byte FREE describes its caller contract, not a measurement of total application footprint.

Each build executes four 47-attempt passes, including expected errors, before, during and after COUNTER installation, including synthetic preserving forwarding. Mapped release bypasses the forwarder. The active and inactive rejection checks continue. BIG ran twice per build through FCFFh. The timing checker compares every paired operation interval. The markers exclude request construction and client result conversion. Both implementations share the same instructions. No claim is made about a separately optimized B decoder or overall application speed.

ADF9h deliberately crosses a page for many operations. The client checks one byte on either side of ordinary mixed requests. MAP checks the result before the destructive release probe. The separate wrapper rejects 28 one-byte length errors, three bad address cases and two invalid selectors, checking a sentinel body after the sequence. These tests cannot detect every stray read or prove protection against incorrect declared memory ownership. The four prior cpmsim snapshot differences persisted. RomWBW showed none. A preliminary assembly truncated long DB lines. Final tables emit at most twelve bytes per line.

## Repeat

Use the parent setup with Python assertions enabled. From tools/studies run on disposable media.

~~~sh
export LOGS="$LAB/f2"
LOW=0 bash mmsformat/run.sh f2
python3 mmsformat/report.py f2
export LOGS="$LAB/f3"
LOW=1 bash mmsformat/run.sh f3
python3 mmsformat/report.py f3
~~~

Require PASS from each report. The low variant moves payloads from B000h and B200h to 6000h and 6200h. The generated integrate-f2 and integrate-f3 directories contain the Z80 sources, assembly listings, terminal logs and traces.
