# Full 16-bit unit range on expanded Z80 emulators

This isolated experiment addresses 65,536 units of 128 bytes each. It requires 8 MiB of payload plus metadata and system memory. Never deploy these fixtures on real media. The test uses hypothetical expansion ports, hard-coded physical maps, exclusive kernel access with interrupts disabled, and a disabled XSUB. No production image is included.

## The boundary case

A 16-bit identifier names each start from 0000h through FFFFh. Links only point forward. A later extent can never start at zero, so zero ends a chain without reserving a handle. A head can still be zero. A zero 16-bit allocation count or stored run length means 65,536. A zero I/O ordinal still means the first unit. A public interface would need to reject accidental zero-size requests before encoding. COUNT returns the 17-bit free count in carry and HL. When HL wraps to zero, the last occupancy tag distinguishes an empty pool from a full one. These conventions belong to the private probe only.

The six entries at 5600h through 560Fh are initialization, allocate, release, read, write and count. A is the owner from 1 to 127. HL is the handle. BC supplies count or ordinal. DE supplies a 128-byte buffer in 9000h–BFFFh. Carry signals failure except for COUNT. The allocator checks the owner and head, prefers a single run, and otherwise joins ascending runs. Allocation scans the full tag array for capacity. The test does not qualify latency, stale handles, interrupted operations or concurrent access.

## Hardware assumptions

Five planes hold tags, two length bytes and two link bytes. Each plane uses the low 16 KiB of four consecutive mapping windows. This occupies 320 KiB of fields at selectors 64–83. On cpmsim the rest of each selected private bank is outside the pool. No attempt was made to minimize reserved banks. An extra 22 bytes of existing common gateway scratch at FF4Fh are overwritten on cpmsim with a copy of instructions already charged to the slot.

| Profile | Modified simulator behavior | Payload |
|---|---|---|
| cp63 | 512 private bank slots, lower selectors via port 21, upper via port 24 | Low 32 KiB in each of banks 256–511 |
| rc63 | 12 MiB backing, 8-bit ordinary selectors and extra lower-window ports 118 and 119 for selectors 256–511 and 512–767 | 512 pages of 16 KiB |

The guest performs all allocator operations and transfers. The emulator changes implement bank selection only. The ROM hash is checked before each RC2014 run. These ports represent a possible hardware extension, not a claim about an existing board. Stock firmware does not discover the extra memory. STAT MEM is used only to confirm the TPA.

## Tests

Each positive run allocates the final unit alone and uses FFFFh as a valid handle. It then joins the two free endpoints around 65,534 occupied units and reads the last unit through the link. The test also rejects an oversized request and an invalid ordinal. It then allocates one whole pool or eight independently owned 8,192-unit objects. Each unit receives its global 16-bit ordinal followed by 126 check bytes. All writes finish before the first complete verification. The probe verifies again after BIG.COM and frees every object. BIG runs again after cold boot. The final check confirms a fully free pool. The eight objects are backing memory only. They do not implement drive letters, directory structures, BIOS I/O or mounting.

Alias controls mirror the upper 4 MiB onto the lower 4 MiB in the emulator. They use the same single-object probe and expect MMS FAIL. See [results](RESULTS.md). The cpmsim and RC2014 resident differences relative to the 2 MiB study include mapper and code changes. They cannot isolate the cost of recovering one identifier.

## Reproduce

Use the [earlier lab inputs](../mms128/README.md), macOS, Udo Munk z80asm 2.1 and Python with assertions enabled. Set LAB to the fixture directory, REPO to the Banked checkout with tools (tested at bdb38362), and KIT to an EmulatorKit checkout containing b145b9003d94af73f92cca7f73c0ab1c6be6951d. Work in an empty scratch directory containing a copy of this study. The expansion script rebuilds copies of the simulators.

~~~sh
set -eu
export PYTHONPATH="$REPO/tools"
(cd "$LAB" && shasum -a 256 -c "$OLDPWD/INPUTS.sha256")
bash expand.sh
for m in cp63 rc63; do
  for c in single eight alias; do
    python3 -B run.py "$m" "$c" >"boot-$c-$m.txt" 2>&1
  done
done
python3 check.py
~~~
