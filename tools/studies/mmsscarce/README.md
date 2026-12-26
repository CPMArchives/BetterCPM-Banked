# Scarce extent records and MAXALLOC

25 December 2026. Isolated BetterCP/M Banked 1.1 Z80 trials, expanded cpmsim EXX and RC2014 RomWBW. [Results and instrument traces](RESULTS.md) · [Parent MAXALLOC](../mmsmax/README.md). Production code, ROM and public ABI unchanged.

## Question

The current first-fit allocator consumes an extent for the first available run even when a much larger run is available later. With one slot left this can reduce the largest grant to 128 bytes. Compare placement strategies and keep MAXALLOC a read-only prediction of the next eligible ALLOC under the selected policy. No reservation or compaction is involved.

## Builds

| Label | Policy | cp bytes before padding | RC bank bytes |
|---|---|---:|---:|
| base | First-fit with parent page shortcut | 2520 | 2521 |
| one | After rollback retry with the largest run if only one slot was free | 2940 | 2941 |
| multi | After rollback retry with up to 16 largest runs when 1–16 slots were free | 3000 | 3001 |
| early | Plan before multi-unit allocation with 1–16 slots at entry and a possible gap | 2986 | 2987 |
| roll | Recheck as each first-fit run is consumed, switch at four slots, scan the whole map | 2991 | 2992 |
| quick | Recheck as above, switch at 16, stop on a proven free suffix, reuse banked scratch | 2992 | 2993 |

Counts include the transfer overlay. The cp helper starts at offset 0BC6h, leaving 22 bytes before it for quick. Its padded bank remains 3,072 bytes. RC leaves 79 bytes of the same reservation. Fixed usage is 512 bytes on cpmsim and 492 plus seven scratch on RomWBW. QUICK uses 80 bytes at 0823h–0872h inside the already reserved STAGE area of the serialized lab service in its bank. Verify exclusive ownership before integration. The comparison between roll and quick changes threshold, scanning and scratch placement together.

## Preferred candidate

Stay with first-fit for ordinary requests. Before taking a further run, check remaining slots. For a single unit or a confirmed contiguous free suffix, normal placement suffices. With one to sixteen slots and a multi-unit remainder, select the largest available runs up to the number of slots, resolving ties in physical order. When fewer than eighteen slots remain, each of the 255 extent pages must already be present. Therefore this final phase has no new extent page charge. NEWD still claims its page as needed before placement. A zero-slot state cannot support a new nonempty extent.

The planner reads the authoritative bitmap cache and other records through XBUF. It tracks lengths and starts in descending order. Once unread space must be entirely free, the final run can be finished arithmetically. For each planned run, temporarily point the cursor at its start, reuse the allocator's existing run consumption and extent creation routines, then preserve the earlier low cursor so skipped holes stay discoverable. The ordinary error path releases tentative state. The planner can choose a shorter final piece of a run.

MAXALLOC models the same first-fit prefix. It tracks simulated extent consumption, subtracts virtual metadata and skips exactly the prefix of free units consumed before selecting the remaining runs with the shared routine. This includes descriptor storage and any earlier extent page growth. The result is specific to this search order. A different choice before the switch could produce a larger grant. No global optimality claim.

## Evidence

Six methods on two profiles, each cold-installed twice, with 19 predictions per cycle. An additional quick client ran seven cases per cycle on each profile. Total 484 predictions, including 104 for quick. For each snapshot the guest checks the expected maximum and tests refusal at one byte more. For each positive result it grants the exact amount, checks the issued serial, releases the test owner and compares accounting. It also compares accounting following prediction and failed allocation. Selected scarce grants exercise QUERY, first/last byte writes and readback. G32 uses a deliberately advanced serial fixture. BIG.COM checks 64,512 bytes through FCFFh twice per cycle. ROM hash checked by the parent RC runner.

The primary workload fills 4,590 entries with individual units. Freeing separated interior objects leaves one-unit holes and a 60,372-unit tail. With N holes and N slots, the tail plus N−1 holes is feasible. At 17 holes the entry-only policies miss that opportunity. At 18 slots the adjacent-hole fixture fits even with first-fit. The 129-byte probe uses the same request across methods. The above-maximum refusal times refer to different request sizes. The single-unit batch includes the initial fill through exhaustion, not a general workload profile.

The additional client leaves five free units at the end and a 40-unit interior run plus one earlier unit. It checks a 5,633-byte grant, full extent consumption and subsequent recovery. Another case starts with 37 slots and 36 holes plus a large tail. A partial 36-unit allocation consumes 21 single units and 15 units from the tail. The initial expected value incorrectly assumed all holes were consumed. The corrected test expects 15 slots and 16 remaining runs, verifies refusal one byte over the revised maximum, and grants the maximum. Only final matched runs are tabulated.

## Reproduction

Run within a disposable tools/studies copy with the expanded mmsmax instruments, LAB, REPO, KIT, assembler PATH and PYTHONPATH, with assertions enabled. Supply fresh suffixes for main and additional runs. The build script derives private clients and services from the parent generators. An existing directory is refused.

~~~bash
set -e
for v in cp rc; do
  for x in base one multi early roll quick; do
    bash mmsscarce/test.sh "$v" "$x" f
  done
  bash mmsscarce/test.sh "$v" stress g
done
python3 mmsscarce/report.py f g >mmsscarce/RESULTS.md
~~~

## Limits

Measured intervals use simulated T-states at 7.372 MHz under DI. Interior runs can require almost a full bitmap scan. The slowest measured interval is not a worst-case guarantee. No physical hardware, production STAGE coexistence, asynchronous recovery, injected I/O failure, in-place resize, arbitrary geometry, full payload verification or public ABI qualification. MAXALLOC assumes no intervening changes, no I/O failure and valid allocator state. Keep the proposed policy provisional.
