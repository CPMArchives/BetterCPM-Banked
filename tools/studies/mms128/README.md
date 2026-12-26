# Reproducing the 128-byte unit MMS experiment

Only use isolated emulators and disposable files. The raw page writes can destroy firmware state or a RAM disk. Do not put the resulting images on real media. The script uses temporary copies, replaces ADMTST.COM, redirects XSUB, patches the recovery call and regenerates the affected CRCs. It does not create production release packages.

Use macOS, Python 3.9+, Udo Munk z80asm 2.1, cpmtools and command-line build tools. Export REPO pointing to a clean checkout with the Banked tools (study harness tested with bdb38362, factory images from banked-v1.1) and LAB pointing to an absolute disposable lab folder. Extract BetterCPM-Banked-1.1-cpmsim.zip into LAB keeping the top-level directory. Put the RC2014 test emulator rc2014-usb, RCZ80_std.rom 3.6.0, the engineering Banked-USB.ide and its FAT fixture Banked-USB.img in LAB. Compare INPUTS.sha256. Local compiler versions may alter emulator hashes. Layout assumptions are specific to these disks. No media or emulator binaries are included.

Run from a scratch copy of the evidence, with assertions enabled. Logs in the copy will be overwritten.

~~~sh
export PYTHONPATH="$REPO/tools"
(
 cd "$LAB"/BetterCPM-Banked-1.1-cpmsim/runtime/cpmsim/srcsim
 mkdir -p ../stage
 make -j4 CC=cc INFOPANEL=NO WANT_SDL=NO MODE=RELEASE DEBUG= ROM_QUALIFY=NO SIM=../stage/cpmsim all
 cp ../stage/cpmsim "$LAB/release"
)
for m in cp63 rc63; do
 for c in normal early wide; do
  python3 -B run.py "$m" "$c" > "boot-$c-$m.txt" 2>&1 || exit 1
 done
done
~~~

The summary must end in PASS for the selected scenario. The corresponding .log shows the actual terminal output with editing and carriage returns. A successful normal or early run prints MMS PASS nine times and a wide run eight times. The assembler listings show each profile's normal build. The wide variant uses different constant values but the same number of bytes. size.py specializes the two platforms. run.py contains the diagnostic wrapper and guest selection logic. test.mac is the guest harness. core.mac contains the code charged to the slot.

Private interface under DI, with the proper kernel mapping already selected

| Address | Operation |
|---|---|
| 5600h | Initialize the table during cold recovery |
| 5603h | Allocate B pages for owner C and return the handle in A |
| 5606h | Release allocation A owned by C |
| 5609h | Read page B of allocation A owned by C into DE |
| 560Ch | Write page B of allocation A owned by C from DE |
| 560Fh | Return the free page count in A |

Carry indicates failure for allocation, release and I/O. Use a 128-byte caller buffer completely within 9000h–BFFFh. Registers and the cpmsim common window are scratch. This interface is private and assumes a consistent table. It has no stale-handle or damaged-chain protection.

## What the prototype measures

The Bank 0 allocation spans 5600h–57FFh. It includes six entry jumps, fixed state and a seven-byte XSUB unsupported response. No XSUB service remains in this build. The recovery patch replaces an existing three-byte instruction. The early variant also adds a test-only guard outside this budget, in the storage service. cpmsim stages 30 bytes of instructions into the existing FF4Fh gateway scratch area for exclusive use during each call.

The allocator reserves 1 KiB at 1C00h–1FFFh externally. Each of the first three 256-byte planes holds one field per potential extent start (owner with head flag, run length, next start). The last plane begins with a 32-byte occupancy bitmap. This trades space for short indexing code, with no independent descriptor ceiling. It differs from the host model's expanding descriptor slabs. A full contiguous run wins. If none fits, the scan must establish enough free units before any mutation, then consume free runs in ascending order. The handle is the first run's start. FFh ends a chain.

Normal and early use 56 units (7 KiB). Wide uses 239 units (30,592 bytes) and maps units 56 onward to additional memory. On RC2014 this crosses 16 KiB pages 36 and 37 after the first 56 units on page 34. Wide borrows RAM disk space without firmware exclusion. Do not enable M: in wide. These are fixed fixture addresses, with no platform discovery or claim of ownership on a live machine.

The guest leaves occupied units 0–1 and 5–6 around a three-unit hole. A four-unit probe must start at 7, then release. An oversized request must fail without consuming capacity. The test fills all remaining space in a single fragmented allocation of 52 or 235 units. It writes and verifies every byte and checks a guard after each read buffer. It rejects invalid ownership, interior handles, double frees, invalid ordinals and an overrun buffer. The final release sequence allocates the entire arena and tests exhaustion. The harness repeats checks across guest storage operations and executes BIG.COM before and after cold boot. This does not measure latency or qualify arbitrary concurrent workloads.

Run `python3 check.py` after all six completed runs to validate the captures and regenerate the results table. The recorded runs used the hashes in INPUTS.sha256. No ROM, disk, or emulator is distributed here.
