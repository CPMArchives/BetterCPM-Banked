# Retaining sector IDs in 128-byte CONFIG rows

26 December 2026 · [results](results.txt) · [previous direct mapper](../mmsrows/README.md)

Both expanded emulators passed the base trial. The separate step-two experiment also passed its focused tests. The original program files and ROM remain unchanged.

## Encoding

The floppy compiler in src/banked/volume-fdb.inc sorts by sector ID to derive a rank, then expands each rank into raw record numbers. At row offsets 36–75 the permutation already preserves skew. The reader divides a selected raw record by the records per physical sector. The remainder selects the subrecord. Multiply the quotient by the step, add the base, then apply any side-specific adjustment.

| Offset from row start | Floppy trial | Existing linear disk |
|---|---|---|
| 15 | Must be zero | Nonzero media class |
| 96 | Lowest physical sector ID | Cluster count low byte |
| 97 | D1h for step one, D2h for step two in the extension | Cluster count high byte |

The writer runs while CONFIG still has the original ID list. It verifies uniqueness and range. The extension additionally checks parity for step two. Untagged, unsupported or non-floppy rows return failure from the private mapper. Old saved rows need reassignment from the catalogue to acquire the tag. Existing BIOS record access does not consume the tag. The mapper relies on trusted CONFIG output. A marker alone cannot validate corrupted rows.

| Trial | CONFIG helper bytes | Mapper including stack | Spare in 512-byte FDF slot |
|---|---:|---:|---:|
| Previous two named formats | 0 | 455 | 57 |
| Consecutive IDs | 57 | 403 | 109 |
| Steps one and two | 84 | 412 | 100 |

The helper is appended to a disposable CONFIG copy named CFGIDS.COM. A three-byte CALL replaces the original three-byte load, which the helper performs on return. Both test copies end below 4000h. This is a fixture-specific binary hook. Production work would change the compiler source. The storage slot remains 0200h–03FFh after early boot. The 256-byte reservation saving over the original four-entry design is unchanged.

## Scope per emulator

* Full suite uses D1h. The test calls the mapper on every record on the first and last track of each of the 20 FORMATS fixtures. It checks ID track, cylinder, side, sector ID, size and subrecord against 1,440 cases from the source definitions. This includes zero-based MMF045 and MMF046. Original CONFIG creates an untagged MMF055 control which must be refused. The first test build lost the last three pointers on an overlong assembler line. Separate declarations and binary address checks now precede execution.
* The parent integration checks cover all 15 services, fixed MMS usage of 512 bytes on cpmsim and 499 including scratch on RomWBW, separate 510-byte XSUB, four 64,512-byte BIG checks and four 327,680-byte MMF055 file comparisons. The private high-memory test bridge and boot ownership limitations of mmsrows apply.
* Compare reads the live B: and P: rows for MMF045, MMF046, MMF055, IBM3740 and MMI008. The stock and experimental compilers agree on every byte outside 96–97. Both fields are checked explicitly.
* Extra uses a CRC-checked disposable catalogue. MMF055 with ID 16 replaced by 17 is rejected by the mapper. IBM3740 covers 128-byte sectors. Modified MMF045 with IDs 100–109 passes before and after CONFIG /SAVE, cold restart and reinstallation of the test services.
* Stock confirms the unmodified CONFIG refuses MMF015. The catalogue gives EXM 0 where the compiler expects 1 for BLM 15 and DSM 191. The stride experiment changes only that field and the catalogue CRC on disposable media. It checks MMF007 (17–26), the MMF015 odd IDs (1–19) and the latter after save and cold restart. It runs BIG and the installer checks. The complete 15-service regression was run on D1h only.

Both 115-entry catalogues have 96 primary ID lists starting at one, 17 at zero, one at 17 and one odd sequence. This counts sorted main ID lists, regardless of device eligibility. It does not qualify 115 formats. Arbitrary gaps, mixed sizes, separate boot layouts, actual mounted disk I/O, production BIOS integration, interrupted saves and physical hardware remain open.

## Reproduction

Use the [parent fixture setup](../mmsrows/README.md) including fdfbin, with fresh output names in tools/studies. Assertions must be enabled.

~~~bash
set -e
for v in cp rc; do
  for trial in full compare extra stock stride; do
    N=$trial bash mmsids/test.sh "$v" "$trial"
  done
done
python3 mmsids/report.py full compare extra stock stride
python3 mmsids/catalog.py
~~~

The archived results also include selected build and verification lines from the full and stride runs. The earlier builders print reference sizes before the final mapper replaces their images.
