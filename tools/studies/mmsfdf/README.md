# Resident XSUB, Function 183 and fifteen MMS services

26 December 2026 · expanded cpmsim and RC2014 RomWBW 3.6.0 emulators · [checked measurements and storage traces](results.txt)

The three components coexisted in the two isolated 63K profiles. This establishes a placement and a working private call path. Production BIOS integration remains open. No ROM, production source or release media changed.

## Budget

| Resource | cpmsim | RC2014 |
|---|---:|---:|
| Bank 0 MMS, including RC scratch, out of 512 | 512 | 499 |
| Bank 0 XSUB at 0C00h–0DFDh, out of 512 | 510 | 510 |
| Storage-bank MMS code and helper, out of 4,096 | 3,942 | 3,903 |
| Other storage-bank MMS reservations | 3,072 | 3,072 |
| Four private 80-byte FDF table entries | 320 | 320 |
| FDF service, state and private stack | 409 | 409 |
| Remaining in new 768-byte reservation | 39 | 39 |
| Combined storage-bank reservation | 7,936 | 7,936 |
| Transient installer COM | 5,189 | 4,996 |
| FDFCHECK.COM | 474 | 474 |
| BIG.COM verified TPA | 64,512 | 64,512 |

The 512-byte ceiling applies to the fixed MMS slot. XSUB retains a separate slot. The service alone cannot share that slot with XSUB. The storage bank now holds four test entries at 0100h–023Fh and the mapper at 0240h–03D8h. A 39-byte gap precedes the existing 0400h–1FFFh MMS reservation. The test consumes no additional bank and no units from the managed pool. Table records contain a 16-byte placeholder header and a 64-byte binding each. A 16-entry table at that stride would require 960 more bytes. These four entries exercise different valid pointers to the same geometry.

## Test design

The script builds the original private Banked FDF service with the same source sections as tools/build_banked.py, changing its origin and table base. It runs the actual Function 183 query and map code. The 1.1 volume mapper normally uses a compiled permutation in src/banked/romwbw/volume-map.inc. Merely mounting an image would not exercise this standalone code. Bank 0 retains the [relocated XSUB](../mmsxsub/README.md). The [integrated MMS](../mmsintegrate/README.md) resident source digests match the parent after serial normalization.

The cold-session installer copies FDF and MMS together into cpmsim bank 3 or RC2014 page 60. The test app copies its short paging routine to B000h, runs with a high stack and interrupts disabled during mapping, restores the application page, and uses standard BDOS random file operations with a DMA buffer at B100h. This private caller is transient. It does not reserve permanent common space or demonstrate a production BIOS gateway. The data file is a synthetic MMF055 record image stored on A:, without a mounted CP/M filesystem inside it.

Each SUBMIT ASK invocation runs XSUB, FDFCHECK and ASK in that order. Each FDFCHECK does the following.

- Check the query signature and refusal of a misaligned pointer, an out-of-table pointer, track 80 and logical record 32.
- Check all 80 × 32 mappings against explicit MMF055 skew, cylinder, side, track ID, size and subrecord expectations. Rotate the selected table slot by track.
- Use returned sector, side and subrecord data to select one image record per track, varying the logical index across all 32 positions. Read its identifying bytes, toggle one byte, write it, clear the memory result and read it back.
- Compare all 327,680 bytes on the host against the expected image using the independent raw_record_map calculation. Successive invocations alternate two hashes, returning to the initial bytes on even passes.
- Require ASK to receive FROM BATCH and PRICE $5 from the pending batch queue without keyboard answers.

There are two scripted invocations around the integrated mixed workload in each of two cold sessions per platform. Combined totals are eight scripts, 20,480 valid address translations, 640 writes with readback, eight complete host comparisons and eight BIG probes through FCFFh. The mixed workload includes overlap, resize, direct mapping and recovery, owner reporting and 4,590-object pressure. The separate 19-case MAXALLOC matrix was not repeated. An earlier control ran the mapper before and after the scripts. Only the stronger in-script trial is tabulated.

## Limits

The monitor covers 0100h–1FFFh of the physical storage page. Marker 204 ends early boot. RC boot accessed 0200h–11FFh, overlapping both new and previous reservations. Install only after that use ends. Marker 201 starts a guest, 202 ends ordinary guests and 241 precedes warm return. Parent checks reject intervening writes or unexplained reads. FDF guest intervals touched 0120h–03D8h. These observations cannot guarantee ownership during every recovery path or driver operation.

The private service is available after startup. A profile that needs it to read boot media would require earlier access or a different location. Before adopting this layout, qualify live BIOS table access, interrupt and reentry handling, storage ownership, alternate formats, actual mounted-media I/O and hardware. The fixture does not equip the shipped BIOS with a new disk driver.

## Repeat

Use the [parent fixture setup](../mmsintegrate/README.md) through media.py, including assembler, LAB, REPO, PYTHONPATH and KIT. From a fresh tools/studies checkout with assertions enabled, build the wider monitor and run both studies.

~~~bash
bash mmsfdf/make.sh fdfbin
bash mmsfdf/test.sh cp
bash mmsfdf/test.sh rc
~~~

The parent generates an initial symlink to intbin. The test replaces it with fdfbin before running. Temporary files include assembly listings, client logs, event data and traces. All writes use disposable media.
