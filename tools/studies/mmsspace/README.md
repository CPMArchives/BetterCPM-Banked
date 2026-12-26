# MMS storage space after MAP and UNMAP

**Earlier storage baseline** — [Dynamic descriptors](../mmsobjects/README.md) now build on this layout. The owner selected the move layout on 25 December 2026. See the [Q6 storage contract](../../../specifications/MMS-Q6-ACCESS.md#approved-storage-layout).

Isolated BetterCP/M Banked 1.1 study, 25 December 2026. All sizes are bytes. The question is how much **contiguous space for growth** can be made available in 0800h–0FFFh, and what this saves across the bank. This study compares working layouts. It establishes no maximum.

| Layout | cpmsim EXX free | Optional cpmsim DMA free | RC2014 RomWBW free | Additional contiguous | Net saved in bank |
|---|---:|---:|---:|---:|---:|
| [MAP baseline](../mmsmap/RESULTS.md) | 1 | 2 | 41 | 0 | 0 |
| [Pack descriptors](pack.md) | 32 | 33 | 72 | 31 | 31 |
| [Pack and shorten COPY scratch](short.md) | 128 | 129 | 168 | 127 | 127 |
| [Pack and relocate data](move.md) | 512 | 513 | 552 | 511 | 31 |

The fixed Bank 0 cost stays at 509 bytes on both cpmsim builds and 496 on RC2014 including seven scratch bytes. XSUB remains displaced. The separate gateway and switcher overlay retain the [MAP experiment](../mmsmap/README.md) limits. BIG checks 64,512 bytes from 0100h through FCFFh with no active mapping. Temporary mappings still require high code and a safe stack.

## Results and interpretation

All nine combinations passed twice, including the cycle after cold restart. All nine alias controls detected the injected failure. The second monitor found zero observed reads and writes in both watched regions between MMS calls on both platforms. During initial RC2014 boot it saw 20,444 reads and 2,283 writes spanning 0000h–07FFh. During installation and the service tests it saw the expected accesses spanning 1E00h–1FFFh on both platforms.

| Combined guest workload, T-states | Baseline | Packed | Short COPY | Relocated |
|---|---:|---:|---:|---:|
| cpmsim EXX | 35,598,991 | 35,682,006 | 65,226,616 | 35,666,837 |
| cpmsim DMA | 20,191,626 | 20,274,726 | 33,371,806 | 20,259,557 |
| RC2014 | 30,671,289 | 30,754,304 | 55,078,494 | 30,739,135 |

Prefer relocation for contiguous growth if the gap can be reserved. It costs under 0.4% on this workload. Each measured MAP/UNMAP pair adds 16 T-states. Packing alone avoids a new reservation. Shortening COPY saves another 96 bytes but increases combined time by 65–83% relative to baseline.

## Where the bytes go

All three variants keep the 512 seven-byte physical extents at 1000h–1DFFh. Separately, 32 service descriptors shrink from eight bytes to seven. QUERY synthesizes a zero eighth byte in the private reply, costing one instruction byte net and avoiding disclosure of the following owner. The new offset is seven times the zero-based slot index, at most 217. No slots or addressable units were traded away.

Three 16-bit shifts use ADD HL,HL with carry into RLA. Serialized RESIZE reuses two loop words. These changes pay for the new index calculation and selectable COPY limit while keeping STAGE at 0BA5h, required by the experimental DMA path. The full-buffer builds still execute the common limit logic. Further instruction savings were not assumed.

The short layout retains the 128-byte STAGE and reduces SAVED from 128 to 32. Overlapping COPY can require more fetches. The move layout retains both full records and puts 480 bytes into an existing 512-byte gap below the storage subsystem at 2000h. Its transient installer initializes the descriptors separately.

| Move layout | Purpose | Bytes |
|---|---|---:|
| 1E00h–1EDFh | 32 object descriptors | 224 |
| 1EE0h–1EFFh | Remaining gap | 32 |
| 1F00h–1F7Fh | SAVED for COPY | 128 |
| 1F80h–1FFFh | Switcher shadow | 128 |

For example, EXX previously had one byte plus the potential 512-byte gap. It now has 512 contiguous bytes at 0E00h–0FFFh and 32 separate bytes. Total potential headroom grows from 513 to 544. The region below 0800h receives no credit. The [earlier extent audit](../mmsaudit/README.md) still applies. Cold restart ends the lifetime of all these allocations.

## Qualification and reproduction

Use disposable sibling copies and the environment in [mmsmap](../mmsmap/README.md). Run `bash test.sh` in a fresh disposable copy for the approved move layout. To generate a single source tree for a subsequent study, use `bash setup.sh cp`, `bash setup.sh dma` or `bash setup.sh rc` in a fresh copy. The optional layout argument to test.sh selects move, pack, short or base for comparison. Use separate directories for each layout. Save stdout as the corresponding Markdown report. The generator modifies scratch files only. The original ROM hash is required. These are expanded emulators with 65,536 units of 128 bytes. They do not model stock capacity.

Each layout runs all three profiles. On either side of COLD the guests run the existing services including a 65,535-byte overlapping COPY and RESIZE, hold all 32 descriptors over BIG and disk operations, check them again and exercise managed mapping including rejection, restoration and last-byte access. Each profile also requires deliberate aliasing to be detected. Reports give raw marker intervals, reads, writes and low/high addresses. The first 202 after 201 measures the combined installation and service workload, including setup and checks. It is not a standalone COPY benchmark.

For the [second monitor](audit.md) rebuild isolated mmsreside cpplus and rcplus with the watch.c filter changed from `if(a<2048||a>=4096)return;` to `if(a>=8192||(a>=2048&&a<7680))return;` in both generated simulator sources before compilation. This watches 0000h–07FFh and 1E00h–1FFFh together in cpmsim bank 3 and RC2014 page 60 (HBIOS 8Eh). From a fresh copy run bash watch.sh with absolute paths to the move run and rebuilt binaries directory. The second monitor covers EXX and RC2014. DMA has the normal functional and alias tests only.

The monitor can miss host accesses bypassing its hooks. Other firmware, faults, interrupts, unrelated extensions and physical boards remain unqualified. A production layout would need an explicit reservation after boot and before installing MMS. The approval covers the development layout. Production enforcement of exclusive ownership remains open.
