# Direct Function 190 return on RomWBW

26 December 2026. Isolated BetterCP/M Banked 1.1, emulated RCZ80_std RomWBW 3.6.0 and expanded cpmsim. [Results](results.txt) and [conditional comparator](../mmsirqonce). All changes apply to disposable images or host probes. cpmsim runs the unchanged control.

| RC measurement | Marker | Direct |
|---|---:|---:|
| Ordinary 4028h to FB5Bh before installation | 20 T | 10 T |
| Same path after installation | 37 T | 10 T |
| Standard 27 measured calls | 317,648,452 T | 317,646,265 T |
| DI to first enabled fetch | 205 T | 205 T |
| Through EI delay | 209 T | 209 T |
| Fixed / separate hook / banked helper bytes | 506 / 24 / 92 | 506 / 24 / 92 |

The ordinary return measurements cover the jump segment only. The base OS jump costs 10 T. The standard workload saves 2,187 T, or 81 T per call, before the masked interval. Peak sender-to-read delay remained 418 T on the standard fastest burst.

## Implementation and assumption

The image builder checks the original bytes at 4017h through 402Ah. Function 190 uses the 19 bytes after its five-byte selector at 13E8h to switch SP to FC22h, push AF, restore IX and IY, clear STATE and jump to 57ECh. This reproduces the necessary part of the gate without INC A, since the destination loads A with 64. The last byte at 13FFh now belongs to the jump operand. There is no mutable selector byte. The ordinary epilogue remains byte-for-byte intact.

This is valid only for a terminal dispatch. The OS gate sets SP to 7000h and calls OSDISP. The private path leaves that stack without executing RET. A nested caller expecting further work would be bypassed. The host observer checks SP=6FFEh and the word 4017h at every observed 13EDh entry on the selected pages. It also checks the next route and times ordinary returns separately before and after installation. The first observer prototype sampled the wrong physical page for the word. All reported runs use page 51 at offset 2FFEh. The observer adds no guest code.

The 506 bytes include 492 base, seven transition and seven scratch bytes. cpmsim uses 512. Existing RC system reservations of 122 and 33 bytes and the 768-byte switcher remain unchanged. The script uses build-specific addresses. Any gate change requires review. Physical hardware, NMIs, arbitrary nesting and third-party RSXs that change the continuation remain outside this qualification.

## Reproduction

Start in tools/studies with the mmsirqready build prerequisites and fresh prefixes. Run each command with no inherited study flags.

```sh
bash mmsirqdirect/build.sh
MARKED=1 bash mmsirqdirect/run.sh e0m
bash mmsirqdirect/run.sh e02
RESTART=1 bash mmsirqdirect/run.sh e0r
BADREQ=1 bash mmsirqdirect/run.sh e0b
WITNESS=1 SWPHASE=1 bash mmsirqdirect/run.sh e0s
WITNESS=1 START_T=1871 bash mmsirqdirect/run.sh e0a
WITNESS=1 QUIET=1 UNARMED=1 bash mmsirqdirect/run.sh e0u
WITNESS=1 START_T=1970 bash mmsirqdirect/run.sh e0p
python3 mmsirqdirect/report.py
```

## Coverage

All 16 boots passed the 15-service markers, 64,512-byte probes, guard and routing checks. Seven direct RC profiles recorded 7,254 Function 190 entries with the expected stack and 2,580 normal returns through the 10 T jump. Of 164 armed handoffs, 20 took interrupts at first eligibility. The separate 27 A3h calls stayed disabled. All 521 scheduled characters arrived. COLD includes reinstallation. The RSX tests cover the inherited counter and chain fixtures only.

The initial e0a timing targeted first eligibility but triggered six earlier system interrupts instead. Retain this as the early control. The later e0p injection comes during the masked interval and yields six first-eligible interrupts with no early handler entries. The inherited assertion requiring at least one early handler in every armed profile was replaced with an explicit zero requirement for e0p only. On its first call DI began at 1921 T, EI at 2122 T, the enabled fetch at 2126 T and receiver entry at 2149 T.
