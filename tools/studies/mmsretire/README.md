# Q7.6 · Retiring slots before a repeated generation

[Traces](RESULTS.md) · [Baseline B](../mmstags/B.md)

Tested 25 December 2026 on isolated expanded cpmsim EXX and RC2014 RomWBW. This is an experiment against the B study in commit 643ca2ed. No production choice, automatic owner assignment, original XSUB service or physical board is implied.

## Contract

Use the existing generation byte and the 255-byte history array. Issue tags 1 through 255. Zero marks never issued. A successful transfer also needs a fresh tag. Refuse the transfer of a final-tag object before changing its owner, leaving the object live. On final release write 80h to the owner byte. Search and trim see an occupied descriptor, but the low seven owner bits are zero so ordinary object lookup rejects it. The extent allocator still recovers the payload. Cold installation starts a new namespace and invalidates old references by convention.

Each slot can issue at most 255 distinct handles in one installation. The active object occupies its slot until release. Even if only one object is in use at a time, eventually all slots retire. High retired slots pin the table width and reduce fragmentation tolerance. At width 255 only 289 extent records remain. A valid operation that transfers ownership may fail before the entire namespace is exhausted.

| Profile | Fixed bytes | Storage bytes | Free storage bytes | TPA |
|---|---:|---:|---:|---:|
| cpmsim EXX | 512 | 2,015 | 33 | 64,512 |
| RC2014 RomWBW | 499 including seven scratch bytes | 1,975 | 73 | 64,512 |

Both add 25 storage bytes to B. Guest intervals after subtracting 18 closing T-states give 11,297 / 10,676 T for ALLOC, 9,938 / 9,827 T for successful TRANSFER and 11,052 / 10,596 T for FREE respectively. Matched B controls used the same disposable images. ALLOC was unchanged, TRANSFER added 62 and FREE added 47 T on both platforms. The 64-pair loop added 3,008 T before retirement. Those timings do not bound the search through retired slots.

## Reproduction

Use a fresh copy of the studies tree. Follow the mmsreside instrument setup with the mms8m expanded build followed by the mmsaudit patch and build using mmsreside/watch.c. Set LAB, REPO, KIT, PATH and PYTHONPATH as for the predecessor. Use the 1.1 cpmsim factory 63 image, RCZ80_std.rom and the 1.1 Standalone Banked-Boot.img. In a fresh LAB run this directory's media.py to create the first IDE slice and synthetic FAT16 USB fixture. Only the first MiB of the sample image is needed for the readme and small copy. The Standalone image has a call at 4DD0h instead of 4DD1h. The runner verifies the original opcode bytes before patching a temporary copy.

From this directory run the following with assertions enabled.

```bash
set -eu
for v in cp rc; do
  bash prepare.sh "$v"
  (cd "$v" && python3 run.py "${v}63" study >x 2>&1)
  cp -r "$v" "strict$v"
  (cd "strict$v" && python3 ../fresh.py && python3 run.py "${v}63" study >x 2>&1)
done
python3 report.py
```

The normal guest exercises the installer, full-size COM program, storage, high slot and table collision tests, stale operations, MAP and the exhaustion workload, then repeats after COLD. The fresh guest starts the exhaustion workload immediately after installation and checks every slot issues exactly 1 through 255 without gaps. It then runs BIG. An initial test generator accidentally checked the slot comparison for a generation increment as well. The corrected check applies only to the returned generation.

225 starts exhaustion. 226 verifies refusal to transfer slot 1 at 255 and rejection of a stale write with the live byte still 33. 227 requires all 255 slots exhausted, final FREEALL, zero vacancies, all 65,536 units free and ALLOC, RESERVE and final QUERY rejected. The strict test issues exactly 65,025 handles through genuine guest calls. On a disposable cpmsim control, changing RRA in RETIRE to XOR A produces MMS FAILR after 226 and before 227. The unmodified B control reproduced stale acceptance after wrap on both profiles.

This trades eventual stale-handle acceptance for deterministic exhaustion. It does not guarantee availability or protect across resets. There is no recommendation to reboot automatically.
