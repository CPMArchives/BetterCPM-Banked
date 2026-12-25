# Live MMS services below the storage bank extent table

[Results and access traces](RESULTS.md) · [Original service contract](../mmsservices/README.md) · [Allocator](../mmscompare/README.md) · [Earlier bank audit](../mmsaudit/README.md)

The isolated experiment installs the twelve private Z80 services into cpmsim bank 3 or RC2014 HBIOS bank 8Eh, low page 60 decimal. Both use Banked 1.1 disposable media with expanded emulator ports. XSUB is disabled. The runner checks the original RomWBW 3.6.0 ROM hash. Never use the patched disks on real media.

| Storage bank bytes | Function | Size |
|---|---|---:|
| 0800h–0B7Dh | Linked service instructions | 894 |
| 0B7Eh–0BA4h | Arguments and working state | 39 |
| 0BA5h–0CA4h | Two records | 256 |
| 0CA5h–0DA4h | 32 descriptors | 256 |
| 0DA5h–0FFFh | Unclaimed gap in this experiment | 603 |
| 1000h–1DFFh | Q4 extent table ceiling | 3,584 |

No inference of free space outside these bounds is intended. Storage code starts at 2000h. Link addresses of five kernel calls change. The Q4 implementation, Q5 service source and guest regression suite are unchanged. The Bank 0 totals include RC scratch, with cpmsim retaining the previous common gateway reuse.

## Cross-bank execution

The common client switches to the storage bank to execute Q5 in place. Calls into Q4 pass through bridge.mac at 9003h–905Eh. The 92-byte gateway selects Bank 0, calls the original entry and restores the storage mapping before returning to Q5. The private Q5 staging record disappears when storage is switched out. Reads and writes therefore pass through a caller-provided 128-byte buffer at A800h–A87Fh. Each record transfer incurs one extra copy. The stack grows down from B000h. The existing test client data window is B000h–BFFFh.

This is a private link convention. A participating client supplies 220 bytes plus stack, entry/exit code and its data buffers. The client area is disposable between calls from separate programs. BIG is free to overwrite it. The 512-byte limit applies to the fixed Bank 0 slot. No additional always-present common dispatcher is demonstrated. A production ABI cannot assume every application leaves these addresses available.

## Test and interpretation

1. ADMTST installs once after startup, zeros the state and runs all twelve service checks from the earlier suite. It retains a 4 KiB object filled with 5Ah and 31 held 4 KiB reservations for owner 17. All 32 descriptors remain occupied and 128 KiB is charged.
2. The client exits. BIG loads 64,512 bytes through FCFFh. CONFIG assigns H, the host or USB hard disk image is mounted, README is read, PIP copies a COM with verification, DIR lists it and ERA confirms deletion. Unmount and save the assignment.
3. Q5CHECK contains the client gateway and validation code only. It has no installer or service image. It requires zero vacant slots, 64,512 free units, 32 owned descriptors with the expected length high byte and all 4,096 payload bytes intact after clearing the destination. FREEALL must restore 32 empty slots and the full-pool indicator.
4. COLD, reinstall and repeat. A reboot is a new lifetime. Reinstalling over live objects is unsafe.

The audit instruments 0800h–0FFFh on the physical storage page. Marker 204 closes the interval at Bank 0 initialization, 201 is client entry and 202 is client exit. The 201 rows immediately following 202 include all intervening commands. Both cycles required zero observed accesses there. RC2014 startup used 0800h–0CFFh before the first 204. A full firmware restart can destroy the image. Untested devices, alternate firmware, bypasses of instrumented helpers, interrupts and recovery faults remain outside this evidence.

Preliminary harness failures exposed FF-filled assembler reservations and an incorrect file-block stride. The final installer explicitly zeroes all state and uses the existing ADMTST and ANSITST blocks at the verified 4 KiB stride on scratch copies. A local diagnostic assembly also collided with a client source name. The final generator uses distinct names and temporary assembly directories.

## Reproduce

Start in a disposable copy of this directory with the sibling studies present. Use the earlier mmsaudit prerequisites including LAB, KIT, REPO, PYTHONPATH and assertions. Run once in a clean directory. The first build prepares expanded emulator sources and the second applies the existing audit with the new watch.c interval.

~~~sh
set -eu
cp ../mmscompare/{core.mac,size.py} .
cp ../mmsservices/{services.mac,suite.py} .
cp ../mmsaudit/{patch.py,build.sh} .
bash ../mms8m/expand.sh
bash build.sh
python3 suite.py
for m in cp63 rc63; do
  python3 -B run.py "$m" >"$m.txt" 2>&1
done
python3 report.py
~~~
