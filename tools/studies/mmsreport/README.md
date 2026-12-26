# Q9 INFO and QUERY fit study

25 December 2026. Isolated Z80 builds on expanded cpmsim EXX and RC2014 RomWBW. [Trace evidence](RESULTS.md) · [Parent allocator](../mmsscarce/README.md). Public ABI, production integration and user display remain open.

## Fit and choices

The parent quick image occupies 2,992 bytes before padding and the aligned cp helper, or 2,993 bytes with the RC overlay. Limits are 0BC6h = 3,014 and 3,072 respectively. The direct 32-bit draft after sharing lookup measured 0BE3h = 3,043 bytes on cp, 29 bytes too large. Its size assertion prevented boot. No failed draft is counted as a passing run.

| Build | Width of memory quantities | Additional STAGE use | cp bytes / spare | RC bytes / spare |
|---|---:|---|---:|---:|
| packed | 24 | 42 bytes including persistent state | 2,985 / 29 | 2,986 / 86 |
| wide | 32 | 42 bytes including persistent state | 2,992 / 22 | 2,993 / 79 |
| tight | 32 | none | 3,012 / 2 | 3,013 / 59 |
| lean | 32 | 20 call-local bytes | 2,992 / 22 | 2,993 / 79 |

All four use the same fixed limits, 512 bytes on cp and 492 plus seven scratch bytes on RC. The cp bank including padding and helper stays at 3,072 bytes. The existing 128-byte STAGE reservation starts at 0823h. The allocator uses its first 80 bytes. Lean uses offsets 80–99 for temporary request, traversal and prediction values, leaving 28 bytes unused. It keeps persistent state elsewhere. This saves space only with serialized calls and verified exclusive ownership. Tight avoids any increase in STAGE use. The 42-byte variants are comparisons with stricter lifetime requirements.

The bindings share owner and full G32 matching, including the lookup hint. The old private descriptor copy is gone. The relocated builds remove an unused word and a write-only batch variable and its stores. Tight and lean also share the successful lookup hint update, remove a redundant XOR and compute logical bytes as half of (256 × units + 2 × valid tail bytes − 256). The host arithmetic check covers every positive size through 8,380,160. It checks the carry formula only. Actual guest calls exercise selected boundaries including 32,768 and 65,536 and their neighbors.

## Experimental replies

Both replies use the lab AVAIL area at AA12h. Values are little-endian. The width W is four in the recommended lean build. Only the outputs use this width. Existing physical counters, size inputs, object handles and maximum capacity retain their parent constraints.

| INFO offset | Width | Meaning |
|---|---:|---|
| 0 | 2 | Live objects including reservations |
| 2 | 1 | Lab interface revision 1 |
| 3 | 2 | Service flags 03FFh in this build |
| 5 | 1 | Active build backend, 1 EXX or 2 mapped LDIR |
| 6 | 1 | Unit bytes, 128 |
| 7 | W | Managed bytes, 8 MiB in this study |
| 7 + W | W | Free bytes |
| 7 + 2W | W | Pool metadata bytes |
| 7 + 3W | W | Reserved rounded bytes |
| 7 + 4W | W | Other rounded payload bytes |

The 27-byte wide response replaces a private 12-byte snapshot. Free + metadata + reserved + ordinary payload = managed. Metadata comprises the 64-unit bitmap and occupied descriptor and extent pages. Outside-pool structures are excluded. This build has no additional reservation category. Bits 0–9 label ALLOC, FREE, READ, WRITE, QUERY, RESERVE, TRANSFER, INFO, FREEALL and MAXALLOC respectively. Flags indicate entry availability in this isolated subset. READ and WRITE are private one-byte probes. No public feature numbers, full transfer semantics, MAP support, hardware detection or availability of omitted services are implied. The build supplies the constants for revision, flags, backend, unit and managed capacity. A variable-pool installer must provide its configured values and arithmetic.

QUERY returns logical bytes at offset 0, rounded payload bytes at W and reservation status 0 or 1 at 2W. The wide result occupies nine bytes. Owner and handle validation are prerequisites. No physical or descriptor fields are exported. No object-wide mapping flag. Unauthorized and stale inquiries return carry and the tested output remains untouched. The shared shift helper also zero-extends MAXALLOC in the wide lab.

For reporting qualification only, the previously empty RESERVE entry allocates an object, sets bit 7 of the owner byte on the marked descriptor and charges rounded units separately. The low seven bits identify the owner. FREE and FREEALL debit held units per released extent. The study rejects direct READ, WRITE and TRANSFER on reservations. This tests real nonzero accounting, not a settled reservation contract or conversion service. The owner is a trusted fixture.

## Qualification

Each of four reporting builds executes twice on each emulator, separated by COLD. Each cycle compares 16 INFO and 24 QUERY attempts with expected data or expected refusal. The direct clients poison the reply and one guard byte before checks except for the initial boot snapshot. Cases include 1,024 interleaved objects, 512 reservations, 37 extents, transfer invalidation, stale and wrong-owner handles, partial records, page reclamation, a failed near-full reservation, exact fit, and mixed owners. The 1,024-object fixture has 131,072 bytes each of reserved and ordinary payload, 22,784 bytes of metadata and 8,103,680 free.

Three further builds (regress = wide, proof = tight, repeat = lean) run the 19-case parent boundary client twice per profile with revised offsets and full snapshot comparisons. They explicitly check all 27 bytes at 4,590 objects and 510 dynamic pages. The 228 boundary checks include exact positive grants, one byte over, rollback, scarce slots and G32 exhaustion. Each of 28 cycles runs BIG.COM twice through FCFFh. The RC runner checks the ROM digest. No physical hardware, interruption, public R/W qualification, dynamic backend selection, other pool sizes, XSUB placement or production workspace coexistence claims.

Use disposable tools/studies copies in the parent instrumented environment with LAB, REPO, KIT, assembler PATH and PYTHONPATH. Keep assertions enabled. Use a fresh suffix.

~~~bash
set -e
for v in cp rc; do
  for x in packed wide tight lean regress proof repeat; do
    bash mmsreport/test.sh "$v" "$x" d
  done
done
python3 mmsreport/report.py d >mmsreport/RESULTS.md
~~~
