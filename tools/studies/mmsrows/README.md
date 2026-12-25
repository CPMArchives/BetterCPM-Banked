# Reading CONFIG drive rows from the banked FDF mapper

26 December 2026 · isolated expanded cpmsim and RC2014 RomWBW 3.6.0 · [measurements](results.txt)

The [four-entry prototype](../mmsfdf/README.md) used 729 of 768 bytes. Both alternatives eliminate its 320-byte duplicate array. The direct version spends 46 extra bytes on code and workspace, saving 274 occupied bytes overall. Its installation starts at 0200h, releasing the 256-byte interval 0100h–01FFh from this reservation. This does not establish that another service can safely own that interval.

| Measurement | Direct | Rebuild |
|---|---:|---:|
| FDF code, stack and data | 455 | 651 |
| FDF reserved bytes | 512 | 768 |
| Remaining bytes inside reservation | 57 | 117 |
| Combined storage reservation including MMS | 7,680 | 7,936 |
| cpmsim T-states per image pass | 19,417,966 | 31,162,337 |
| RomWBW T-states per image pass | 78,516,092 | 90,325,749 |

Timing covers the guest checks and BDOS file I/O between markers 201 and 202. It excludes CONFIG and host verification. Compare variants within one emulator. The earlier four-entry caller did different work.

## What changed

The test caller supplies IX = 0 through 15 to private Function 183 operation 1. The resolver checks the device and pointer in LINKS at 7800h against 3100h + 128 × letter. RomWBW maps pages 60 and 61 and restores 52 and 53. cpmsim maps bank 3 and restores 1. The caller runs at B000h with a high stack and interrupts disabled during the call. No production gateway is installed.

For a uniform format with contiguous IDs starting at one, divide the raw record ordinal by the records per sector. Add one to the quotient for the ID and use the remainder for the subrecord. The direct mapper retains the original side logic using the cylinder count at row offset 14. Reconstruction samples the first record of each sector, builds a temporary 64-byte binding and invokes the existing search.

Both assume trusted CONFIG data for two named geometries. The name and geometry checks do not authenticate a custom definition. The host check shifts all MMF055 IDs down by one and obtains an identical permutation despite different bindings. A generic implementation must preserve the missing ID information or constrain supported formats. Mixed sectors and custom IDs remain open.

## Coverage

Each variant on each platform ran two cold sessions with all 15 MMS services, XSUB at 510 bytes and the fixed 512-byte MMS allowance (512 used on cpmsim and 499 including scratch on RomWBW). BIG checked 64,512 bytes through FCFFh four times per combination.

* Swap B: configured as MMI008 into A:, check track 3 record 4 from the moved boot disk and swap back. The initial cpmsim C: was inactive, so the final test uses M: RAM as the working drive there and C: on RomWBW.
* Configure B: through P: as MMF055, change P: to MMI008, check its result, disable it, check rejection and restore MMF055. Reject native A:, index 16, track 80 and record 32 in the main probe.
* With XSUB input pending, rotate across B: through P: for 2,560 logical positions per pass. Each position is checked on one drive. Modify and reread 80 records and verify the full 327,680-byte file on the host. Repeat four times per combination. The image is a file on the boot drive. The virtual letters supply geometry only.
* Parent checks enforce the MMS exercises and monitor storage accesses between clients. Marker 204 captures early boot, which still overlaps reserved memory on RC2014. Install after boot only. Cold recovery, interrupt safety, mounted-media BIOS traffic and physical machines remain unqualified.

## Reproduction

Follow the [integration fixture setup](../mmsintegrate/README.md) through media.py. Run from tools/studies with assertions enabled and fresh output names. The parent first builds the old mapper as a reference. The second builder replaces that image before installation.

~~~bash
bash mmsfdf/make.sh fdfbin
for v in cp rc; do
  for variant in direct rebuild; do
    N=rows$variant bash mmsrows/test.sh "$v" "$variant"
  done
done
~~~
