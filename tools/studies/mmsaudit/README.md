# MMS storage bank ownership and performance

[Measured results](RESULTS.md) · [cpmsim intervals](boot-study-cp63.trace) · [RC2014 intervals](boot-study-rc63.trace) · [Original allocator](../mmsbank/README.md)

The same isolated Banked 1.1 allocator fits 512 bytes on cpmsim and 504 plus 7 bytes of scratch on RC2014. XSUB remains disabled. The cpmsim common gateway assumption is unchanged. Both guests ran BIG through FCFFh with the table full. Neither the ROM nor production images were edited. The private calls run with interrupts disabled.

## Who uses 1000h through 1DFFh?

| Phase | cpmsim bank 3 | RC2014 page 60, HBIOS 8Eh |
|---|---|---|
| Initial boot to first Bank 0 entry at 5600h | No observed access | 33,306 reads and 526 writes within 1000h–11FFh |
| First entry to probe | No observed access | No observed access |
| Live table between guest calls | No observed access | No observed access |
| COLD, recovery Verify and Boot | No observed table access, two initialization entries | Same |

The cpmsim [gate](../../../src/banked/cpmsim/linear-gate.mac) selects bank 3 and copies 4000h bytes to 2000h. The RomWBW [boot program](../../../src/banked/romwbw/boot.mac) starts at 1000h in the user bank. The [storage module](../../../src/banked/romwbw/volumes.mac) enters at 2000h and 2003h with catalog at 3000h, maps at 5000h, state at 7000h and links at 7800h. The [recovery shadow](../../../src/banked/recovery-warm.mac) at 1080h in the trial layout belongs to Bank 0. Equal addresses in different banks need separate accounting.

A defensible provisional contract gives the boot program ownership until handoff, then reserves the entire 3,584-byte window for MMS until cold recovery begins. The experiment does not enforce that contract. INIT resets the active end in Bank 0 without wiping records. Verify and Boot share the patched recovery path. Treat entering cold recovery as destructive to MMS state even if the table bytes survive. No claim of persistent allocations across firmware restarts is justified.

## Workload and observations

The runner creates fresh media copies, checks CRCs, redirects the existing XSUB slot and uses the previous probe's byte comparison. It grows 512 distinct one-unit objects, times calls along the way, then leaves the complete table live across command returns, STAT MEM, BIG, CONFIG assignment, host or USB hard disk image mount, README read, verified PIP copy, directory listing, confirmed erase, relisting, unmount, RAM disk assignment, verified RAM copy, listing and CONFIG save. RC2014 adds a failed FAT directory lookup and a USB floppy image mount and unmount. The first exploratory RC2014 script stopped at ERA confirmation. The final runner answers Y on its disposable copy. Both guests compared all 3,584 bytes, invoked COLD, selected recovery Verify then Boot, repeated the sweep and compared every byte again.

The counters cover the selected cpmsim memory helpers including DMA and RC2014 mapped page accesses. They cannot exclude direct host memory writes bypassing those helpers, other firmware, interrupts, third-party code, different media or error paths. Firmware reboot, damaged media, minimal recovery and physical boards remain open. The earlier [buffer tests](../mmsbank/test.mac) cover 9000h–BF80h and invalid starts. These timings use A101h. Visibility of switched-out buffers and public ownership checks remain unresolved.

## Timing method

Guest OUT instructions to instrumented port 115 bracket each CALL. Subtract 11 T-states for the boundary instruction. Adjacent markers measure 11 and a 128-byte LDIR measures 2,683 after subtraction. Six sizes and nine calls per size agree exactly across both sweeps on each guest. Setup, register loading, validation by the harness and terminal delays are excluded. Include the call, dispatch, copy and return. The report converts cycles to illustrative milliseconds by dividing by 7,372. Hardware wait states, contention and interrupt response are unmeasured. These are deterministic emulator counts, not measured wall time.

Trace columns are marker value, elapsed T-states, reads, writes, minimum and maximum physical offset in hexadecimal. Each marker closes the preceding interval. 204 records Bank 0 execution at 5600h, 201 enters the guest probe, 202 leaves and 203 starts fragmentation after the final comparison. Other values are accumulator contents. The positive controls include seven bytes read for the first record and 3,584 for the last. Markers run only in the test environment.

## Why fragmentation matters

After the second sweep, remove every even handle. This leaves 256 isolated holes, 256 live objects and a contiguous tail of 65,024 units. A 256-unit request consumes every hole. Read its last unit and free it. A 257-unit request then fills all 256 free record slots before reaching the tail. The allocator cannot describe the remaining unit, rolls back and signals failure. The guest checks 65,280 free units, frees every surviving odd handle and confirms 65,536 free. The rollback test checks accounting and surviving handles, without checking payload contents.

The packed array shifts 232,064 bytes of table writes during the successful fragmented allocation including record creation, then 458,752 bytes during release. Last-record transfers cost 457 additional T-states per preceding record in this workload. A dedicated metadata bank would not remove that scan. A contiguous-first search could avoid this failed request and repeated movement at the possible cost of another scan when no contiguous space fits. A cached lookup could help repeated transfers but must survive record shifts or be invalidated. Both remain proposals. No acceptable maximum interrupt-off time has been specified.

## Reproduction

Use the [mms8m setup](../mms8m/README.md) including the same KIT, LAB, REPO and fixture checks. Work in a fresh disposable copy of the studies tree on macOS. Do not use real media. Python assertions are required. Build once from clean inputs because the patches are applied in place to simulator copies.

~~~sh
set -eu
export PYTHONPATH="$REPO/tools"
cd mmsaudit
cp ../mmsbank/{core.mac,size.py,test.mac} .
bash ../mms8m/expand.sh
bash build.sh
for m in cp63 rc63; do
  python3 -B run.py "$m" >"$m.txt" 2>&1
done
python3 report.py
~~~

The two builds first prepare the expanded simulators and then instrument them. Compiler and terminal timing can affect hashes and boot totals. Study sources and traces contain no emulator or disk binaries.
