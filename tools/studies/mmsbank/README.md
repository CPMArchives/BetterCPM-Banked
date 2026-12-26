# Growing the MMS table in the storage bank

[Captured results](RESULTS.md) · [Earlier dynamic tables](../mmsdynamic/README.md) · [Expanded paging fixtures](../mms8m/README.md)

This is an isolated Z80 experiment for BetterCP/M Banked 1.1. Use only disposable copies. The probe writes system memory and disables XSUB. It has no production install path.

## Memory accounting

| Profile | Metadata mapping | Slot at 5600h–57FFh | Additional existing space |
|---|---|---|---|
| cp63 | cpmsim bank 3 | 512 bytes | 22 bytes of copy code and 7 scratch bytes within the existing 30-byte common window starting at FF4Fh |
| rc63 | RC2014 RomWBW 3.6.0 HBIOS bank 8Eh, low page 60 decimal | 504 bytes plus 7 scratch bytes at 57F9h | Copy routine included in slot |

The 512-byte limit measures the fixed Bank 0 slot. The cpmsim gateway is copied into common memory during calls. Its scratch area begins at FF66h. The probe itself is a transient program. Neither profile reserves a permanent transfer buffer. The original ROM hash is checked before running.

The sorted table begins at 1000h, below service code at 2000h. The test leaves 0000h–0FFFh and 1E00h–1FFFh outside the table. LIMIT points just past active records. Each holds a start unit, length and handle as little-endian words, followed by the owner byte. A zero span encodes 65,536 units. One extent costs 7 bytes and eight cost 56. At 512 extents the active table occupies 3,584 bytes. Creating holes can increase records per object. Exhausting records can cause allocation failure even with payload RAM free.

CEILHI is a trusted kernel byte. Only 17h and 1Eh are tested and supported here. Both boundaries fall exactly between records. Change the value only when empty. The equality check assumes valid state and an aligned ceiling ahead of or equal to LIMIT. Arbitrary changes can corrupt memory. Deletion compacts the array. Growth changes active length within a bounded region. Unused space remains unavailable to other clients unless separately coordinated. No additional metadata selector is used.

## Transfer contract

The private entry points at 5609h and 560Ch read and write one 128-byte unit. A identifies the owner, HL the handle, BC the ordinal and DE the caller buffer. Carry signals failure. A start between 9000h and BF80h inclusive keeps the last byte at or below BFFFh. The caller must own the buffer and avoid its code and stack. The range check cannot establish ownership. A buffer in switched-out memory still requires staging by the caller. These are trusted, non-reentrant calls with interrupts disabled.

## Guest checks

1. Allocate 512 separate one-unit handles, reject number 513, then return to the shell. Assign H with CONFIG, mount the sample image, read its README, unmount and save assignments. Re-enter, check LIMIT at 1E00h, compare all 3,584 bytes to their expected records and release every handle in reverse order.
2. Set the 256-record ceiling. Force a failed fragmented allocation after opening a hole, check the free count, reuse the hole and free the table. Exercise handle FFFFh and join the endpoints around 65,534 occupied units. Accept a write from 9000h, write from BF80h and check the marker through the fragmented handle at B101h. Reject an invalid ordinal.
3. Restore the 512-record ceiling. Allocate all 8 MiB in one object or eight 1 MiB objects. Write all units from A101h, then verify all bytes at B301h with a trailing guard. Reject both directions at 8FFFh, BF81h and FFFFh and a wrong owner. Check a sentinel at the old A000h address. Run STAT MEM and BIG.COM, verify the full payload again and free it.
4. Fill 512 records again. Cold boot with the table live, exercise BIG.COM through FCFFh again and check for 65,536 free units. This tests logical reset, without requiring erasure of stale bytes.
5. Separate alias runs deliberately mirror the upper 4 MiB onto the lower 4 MiB and require guest failure. The payload uses experimental emulator ports 24 or 118/119. An 8 MiB sweep does not qualify stock hardware or implement RAM drives.

The storage checks cover specific command paths. Firmware boot use, recovery, alternate disk drivers, asynchronous access, latency and coexistence with other gateway clients still require qualification. Production adoption requires a verified post-boot ownership agreement for this range.

## Reproduce

Use the mms8m prerequisites, fixture checksums and environment. In a disposable copy of the studies tree, start in mmsbank with assertions enabled. Keep the original expansion script alongside its inputs. The runner saves listings, terminal captures and summaries locally.

~~~sh
set -eu
export PYTHONPATH="$REPO/tools"
(cd "$LAB" && shasum -a 256 -c "$OLDPWD/../mms8m/INPUTS.sha256")
bash ../mms8m/expand.sh
for m in cp63 rc63; do
  for c in single eight alias; do
    python3 -B run.py "$m" "$c" >"boot-$c-$m.txt" 2>&1
  done
done
python3 check.py
~~~
