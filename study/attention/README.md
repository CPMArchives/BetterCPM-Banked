# Q1.3.3.2.2 · Operator requests with eight outstanding characters

Recommend E as the platform policy. D worked on both managed emulator
links. C also worked on an isolated cpmsim build. B remains unqualified.
This investigation makes no release assignment or default key choice.

## Six disposable BASIC boots

| Profile | Fixed MMS code | Maximum COM before and after | D, shared link | C, auxiliary at capacity |
|---|---:|---:|---|---|
| cpmsim 63K | 512 bytes | 64,512 | [pass](cpmsim-mms-trial.txt) | [pass](cpmsim-mms-aux.txt) |
| cpmsim 62K | absent | 63,488 | [pass](cpmsim-62-trial.txt) | [pass](cpmsim-62-aux.txt) |
| RomWBW 63K | 506 bytes | 64,512 | [pass](romwbw-mms-trial.txt) | Unqualified |
| RomWBW 62K | absent | 63,488 | [pass](romwbw-62-trial.txt) | Unqualified |

Each run verifies reference common, bridge, system, RSX and MMS component
metadata, compares the 63K fixed kernel in its padded 512-byte slot and
checks STAT MEM. The earlier [full-queue failure](../resume/README.md)
used an eight-character queue. Its capacity is unchanged. The new input
and monitor helpers occupy 68 and 31 bytes in their Bank 0 slots, up
from 55 and 21. The control and LIST blocks still occupy 91 and 87.
Raw byte counts include padding. These experimental builds replace
earlier study code and do not establish integrated release fit.

## Experiment

A printer RSX simulates a permanent refusal. BURST waits in BDOS LIST.
The terminal offers 200 bytes, including two copies each of literal
Ctrl-] R and Ctrl-] S. It forwards eight decoded characters and keeps
192 upstream. Retry must cause a second failure indication while zero
credits remain. Skip must let the same program emit a progress marker
before it makes its first console read. The program checks all 200
bytes in order. The host counts exactly 200 credit returns.

Separately, unmodified Digital Research PIP 1.5 skips a refused LIST
transfer, copies a record and prints Z after resume and retry in one
interactive invocation. The fixture checks one acceptance and the last
byte. PIP and the copied record are read back from the returned media
and compared byte for byte. The saturation test uses BURST. PIP tests
application continuation under ordinary interactive traffic.

A preliminary RomWBW harness reassigned the paste variable to the disk
image. The guest detected an incorrect first byte. The final harness
keeps these separate and verifies the entire host sequence against the
bytes embedded in BURST before starting. Only corrected receipts appear here.

## D, managed shared link

In the old poller, a full FIFO prevented even reading an operator
request. The new poller decodes the next frame first. The terminal
counts every outstanding application character, including in-flight
data. Only a real BIOS dequeue grants one replacement credit. Status
queries do not grant credit. Control frames consume no application
credits and remain eligible to transmit at zero. Traffic is paced to
the virtual UART. The experiment measures ordering and progress, not
maximum throughput or worst-case latency.

The seven-bit test protocol doubles a literal 1Dh on input. Control
frames use 1Dh followed by R or S. The reverse direction quotes 1Eh
on the ordinary BIOS console path. A raw 1Eh followed by plus grants
one credit. BURST emits that pair as ordinary data before the failure
and the host verifies it survives. The experiment assumes a cooperating
adapter, a known empty starting queue, serialized frames, a live link
and a scripted bell indication. Interactive command entry outside the
paste uses paced echoes. There is no negotiation, reconnect recovery
or protection for raw output that bypasses the adapter. Excess application
data beyond credit produces a fault marker and loses that byte. This
is a feasibility probe, unsuitable for unmanaged terminals.

## C, separate input

For two additional cpmsim runs the guest explicitly polls auxiliary
port 5 when the application queue is full. A private cpmsim source
build uses a nonblocking open of its per-session auxiliary input FIFO.
Only Retry and Skip at saturation use this channel. Normal input and
the later PIP session retain the managed path. No global simulator
FIFO is used. This demonstrates an independent transport at capacity
and still requires the port to be available for administration.

The [pinned EmulatorKit source](https://github.com/EtchedPixels/EmulatorKit/blob/b145b9003d94af73f92cca7f73c0ab1c6be6951d/rc2014.c)
selects the ACIA and clears SIO selection with the -8 option used by
this RC2014 profile. The -c option adds CTC and -R adds RTC. No second
operator UART was demonstrated in this configuration.

## B and remaining guarantees

A host pseudo-terminal BREAK request at saturation produced no visible
response during the short observation interval. There was no dedicated
guest BREAK detector. This cannot establish delivery of a hardware BREAK
or rule it out. A platform would need an independently detectable event
and a way to carry the subsequent choice.

The guest runs the service while polling inside an OS device wait. This
does not establish delivery during a stalled firmware call, disconnection,
direct port I/O or application code that never enters the OS. An interrupt
or scheduler would need separate qualification. Preserve conventional
operation on links without a qualified control path.

## Reproduction

Prepare the four reference disks, input kit and DRIVER_LAB as described
in [drivers](../drivers/README.md). Use private media and blank MD0.
From a fresh study/attention tree run `bash campaign.sh` for the four
managed-link tests. To include the two independent tests run
`bash campaign.sh "$RUNTIME"` instead, pointing RUNTIME at the Banked
1.3 R2 cpmsim runtime source root containing z80core, iodevices and
cpmsim/srcsim. Use Python with assertions enabled. Run
`python3 -B verify.py` to recheck the six saved receipts alone.
