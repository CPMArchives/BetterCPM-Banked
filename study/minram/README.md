# Coordinator handoff · Banked 1.4 MMS minimum memory

30 December 2026 · [PR 120](https://github.com/CPMArchives/BetterCPM-Banked/pull/120) · Emulator engineering study · No merge or release

**One production blocker.** Allocation just beyond MAXALLOC breaks both released full profiles. Integrate the tested run bound into both banked service sources before closing MMS. Preserve the existing negative discovery path, platform layouts, full-pool sizes and opt-in storage policy. No additional minimum-memory port, CCP change or public ABI decision is needed to do that. This is implementer evidence awaiting independent review.

## What the numbers mean

| Measured layout | Addressable RAM, KiB | Fixed MMS bytes | Managed bytes | Idle free bytes | Largest fresh object, bytes | Best observed MAP, bytes |
|---|---:|---:|---:|---:|---:|---:|
| cpmsim 62K fallback | 416 | 0 | 0 | 0 | — | — |
| cpmsim plain 63K | 460 | 0 | 0 | 0 | — | — |
| cpmsim MMS declined, 12–15 banks | 460 / 496 / 532 / 568 | 512 | 0 | 0 | — | — |
| cpmsim 1 bank experiment | 496 | 512 | 32,768 | 23,936 | 23,680 | 23,040 |
| cpmsim 2 banks | 532 | 512 | 65,536 | 56,704 | 56,448 | 32,512 |
| cpmsim 3 banks | 568 | 512 | 98,304 | 89,472 | 89,216 | 32,768 |
| cpmsim 4 banks, default geometry | 604 | 512 | 131,072 | 122,240 | 121,984 | 32,768 |
| RCZ80_std plain 63K or 62K | 512 | 0 | 0 | 0 | — | — |
| RCZ80_std MMS awaiting claim or declined | 512 | 506 | 0 | 0 | — | — |
| RC 1 bank experiment | 512 | 506 | 32,768 | 23,936 | 23,680 | 16,128 |
| RC 2 banks | 512 | 506 | 65,536 | 56,704 | 56,448 | 16,384 |
| RC 3 banks | 512 | 506 | 98,304 | 89,472 | 89,216 | 16,384 |
| RC 4 banks | 512 | 506 | 131,072 | 122,240 | 121,984 | 16,384 |
| RC full claim, default geometry | 512 | 506 | 253,952 | 244,992 | 244,736 | 16,384 |

Dashes mean unavailable. No MAXALLOC or MAP call is promised there. For missing startup files the enabled image retains its fixed cost and original RAM geometry but exposes no pool. Active rows use the repaired experiment. Stock full builds advertise the same initial numbers but fail the over-limit control. MAP values came from a fresh maximum-size object, searching at 128-byte offsets and retrying one byte above the best span. Layout and fragmentation matter. The 64 KiB write/read test used transfers, never one mapping.

**cpmsim.** Port 20 selects the count, port 22 the split. Count the common area once. At 63K this gives 36N + 28 KiB. Banks 0–2 plus common use 136 KiB, bank 3 remains outside the pool, and 4–11 retain RAM256 with 32 KiB data per bank. The remaining 4 KiB per private storage or pool bank is outside that budget. The OS requests 12 banks before MMS. Eleven halted at boot on both layouts. The released installer requires exactly 16 and uses 12–15. Reduced builds change the count, placement and bounds together. At 62K the split gives 12 × 32 + 32 KiB. These figures describe distinct emulated RAM, not emulator process memory.

**RomWBW.** Unmodified RCZ80_std 3.6.0 expects 512 KiB RAM plus separate ROM. Three private 32 KiB banks and common total 128 KiB. MD0 owns 256 KiB and the other 128 KiB remain outside the core and pool. Only after an explicit exclusive claim may 248 KiB be managed. The first 8 KiB stay protected. The capped experiments use the last N banks and retain exclusion of the entire disk. They give no RAM back to firmware. At 496 KiB the highest 16 KiB page was missing and the firmware did not reach its menu. The 128 and 256 KiB truncations also accessed that missing page. These are controls on this ROM and contiguous mapping only. No inference about custom firmware or other boards follows.

**Hypothetical 128 KiB core.** A 120-byte boot probe ran with three 32 KiB private regions, one common region, bank-end sentinels, stack and private refusal routine. Two banks failed the count requirement. This is a mapping model only. With the exact four-region assumption, no other reservations and equivalent service placement, 128 / 160 / 192 / 224 / 256 KiB would yield 0 / 1 / 2 / 3 / 4 spare banks. Apply the corresponding measured pool rows as estimates only. A 128 KiB Model 4 boot and its gateway are unqualified. A 256 KiB recommendation would provide a useful 121,984-byte initial maximum on that model. There is no universal 256 KiB minimum. For current users recommend the full default profiles. For port developers target three available banks for a 64 KiB object, four for headroom. Do not advertise a smaller supported machine on these results.

## What failed in 1.4

On clean disposable full images issue ALLOC for 121,985 or 244,737 bytes respectively. Both requests round up one unit beyond the payload budget while still fitting the gross free count. The descriptor and extent need two more units. At the last bitmap boundary RUNMAP asks BITPTR for the next page. Linear control reports success and impossible accounting (free 0x7E2300 with only 0x20000 managed in the exhaustion sequence). RC returns 0Dh and subsequent INFO fails. Both were reproduced without prior application allocations. This establishes incorrect accounting and loss of service. The tests do not establish damage to external files.

The experimental fix in pools.py checks the next ordinal's high byte before a new page lookup. At the physical limit it ends the current run and leaves unmet demand to existing retry and rollback logic. Use 4 for linear and 8 for full RC, including the protected prefix. Five bytes are added to banked code, zero to fixed memory. The test-only relinker applies the change to isolated source copies. No production sources were edited.

Repaired sequence in hex for oversize, exact, INFO, MAXALLOC, another byte, FREE, stale FREE, exact again, FREEALL, INFO, MAXALLOC was **09 00 00 00 09 00 05 00 00 00 00**. At exhaustion free and MAXALLOC were zero. INFO remained live. Cleanup restored both original counts. Fragmentation tests made six 2,048-byte objects, released alternating objects, allocated the predicted remainder, queried survivors and restored the original maximum. The largest payload was written and read back in chunks on every row. Two banks refused 65,536 bytes with SPACE. Three verified every byte.

## Zero-pool response matrix

| State | Discovery and old clients | Reporting |
|---|---|---|
| Plain 63K | FD00h without BCPB, SDK FFh | No MMS totals, DETAIL invalid |
| 62K fallback | F900h, SDK stops before probing FD00h, FFh | Ordinary STAT MEM works, DETAIL invalid |
| Declined, pre-claim or missing early file | BCPB alone insufficient, keyed 180 lacks MM, SDK FFh | MMS-aware utilities report unavailable. Missing command identified at startup |
| Failed RC recovery | No safe ownership implied | Recovery refused and MD0 unverified remain distinct diagnostics |
| Active with capacity | Keyed 180 returns HL=4D4Dh, DE=0100h, SDK 00h | CONFIG summary and STAT detail show real counts |
| Active but exhausted | Existing installation, INFO succeeds, MAXALLOC zero, ALLOC returns 09h | Space returns after release |
| Faulted RC control | Discovery can still succeed, request returns 0Dh | INFO failed. Stop use and recover |

Function 180 controls DE=0 and 1234h returned HL=0 with DE unchanged in the probes. Existing dispatch and BV code were unchanged. The unmodified SDK MAP example reported No MMS or completed a write, UNMAP and readback. An SDK client used its local buffer on absence or SPACE. A client requiring 64 KiB must decline in either case. Raw 190 without discovery returned A=00h even on invalid requests in the unavailable controls and supplied no usable result. Never treat it as a presence test.

**Comparison only.** Existing refusal costs zero additional bytes. A private status routine occupied 9 bytes (HL=DE=0, A=FFh). A separate 209-byte handler tested direct empty responses. Neither includes BDOS routing or signature changes. Together they occupy 218 bytes before integration. They were called privately in high memory, never published as MMS. The 209-byte experiment returns basic INFO version 0100h, unit 128 and all other fields zero, zeros 1,536 owner bytes and returns MAXALLOC zero. It lacks recovery state and complete public dispatch. Do not add it to the existing fixed slot or advertise it to SDK callers.

| Tested request | Private empty A, hex | Active A, hex |
|---|---:|---:|
| ALLOC and RESERVE, one byte | 09 | 00 |
| FREE, READ, WRITE, FILL, COPY, QUERY, RESIZE and MAP with null handle | 05 | 05 |
| TRANSFER without authority | 06 | 06 |
| INFO both forms, FREEALL and MAXALLOC | 00 | 00 |
| Block selectors 14 and 15 | 01 | 01 |
| INFO length 33 | 02 | 02 |
| ALLOC zero | 04 | 04 |
| FCFFh or null header, owner report above F700h | 03 | 03 |

The true UNMAP uses the high gateway. With no mapping the direct active probe returned 03h for null DE at ordinary entry. A private empty routine has no mapped entry. Successful live release, abandoned mapping, warm cleanup and grants used the full implementation. IX=1234h, IY=5678h, SP=F900h and the F800h sentinel survived the matrix. Additional empty tests checked overlap refusal, both owner-table guards, all owner bytes and failed allocation output preservation. The comparison does not qualify a new public stub or a full precedence proof for combinations of invalid arguments.

## Where the bytes go

63K means 64,512 bytes through FCFFh, fallback 63,488 through F8FFh. The fixed component occupies the existing 512-byte slot including scratch (RC pads six bytes). The pre-existing 768-byte 63K switcher is separate. Outside the fixed charge, the early entry uses 9 bytes in 40 reserved, the cold guard borrows two 127-byte CCP buffers, and the installer uses temporary TPA space with SP=B000h and relocated code at C000h. The 510-byte XSUB placement remains at 0C00h. STAT DETAIL uses transient A000h request space and A100h–A6FFh owner output.

| Linked bytes | Linear | RC |
|---|---:|---:|
| Banked body before / after | 4,514 / 4,519 | 4,621 / 4,626 |
| Service tail | 1,320 | 1,385 |
| Overlay / interrupt code | 106 / 217 | 94 / 109 |
| MMSINIT.COM before / repaired full | 6,784 / 6,784 | 7,230 / 7,235 |
| Reduced 1–3 bank MMSINIT.COM | 6,784 | 7,245 |
| MRECOVER.COM | absent | 1,152 |

These are overlapping linker and file views. Do not add them. RC installer files round to 7,296 disk bytes. The pool already includes 8,704 pinned bytes. Initial bitmap costs 128 bytes through four banks or 256 for full RC. In the single maximum-object run, metadata grew by 256 bytes to 384 or 512. Total peak non-payload charge for that workload was 9,088 or 9,216. Additional objects and fragmentation can cost more.

## Evidence and scope

The recovered workspace contained the 1.4 release controls, reduced images, initial fixed runs and a pending candidate. The continuation added clean reproductions, fallback, fragmentation, guard, release and negative tests and reran the regression suite on the repair. The evidence archive separates those runs. The plain, fallback and active controls ran maximum COMs, listed RCP.CPX, exercised nested menus and seven cumulative SHELL load/unload admissions followed by eighth refusal. The ordinary 1.4 driver sources, firmware, switcher and RSX admission code were unchanged. Reuse the 1.4 driver qualification in study/device-io. This was not a fresh physical driver or timing campaign. MD0 assignment, occupied directory, interruption, restart and refusal cases remain in the regression suite. All RC claims were disposable emulator sessions.

Production recommendation is limited to the run bound plus regression tests and client guidance. Reduced layouts remain experiments. The current installer, RC firmware restriction and lack of physical hardware are deployment limits. None requires a public ABI change or completion of dynamic CCP. No independent assessment, publication or merge was performed.

## Regression and replay

29/29 original and 29/29 repaired integration cases returned success. The original suite misses the over-limit defect. Both campaigns used the same private 1.4 adapter for the older 1.3 banner and ERA confirmation text. These results are distinct from the ten repaired profile runs. results.txt gives managed, idle free, MAXALLOC and observed MAP in bytes. In raw transcripts the initial “map test” print is a historical guess. The actual measured result is the three hex digits before “MAP boundary passed” multiplied by 128.

Use an empty lab with the 1.4 source directory named repo, augmented with this study. The source field in the official kits is e9a2789f7b93220731aaef17eb9fdd741422d1d4. The release merge is ece5d1fd0651db99a342328ae705c06e1c94e55b. PR 120 contributed instructions only. All six release ZIP hashes passed. Unzip the cpmsim and both standalone packages below kit. Provide z80asm 2.1 as bin/z80asm and the matching RCZ80_std ROM as rom. Unpack EmulatorKit b145b9003d94af73f92cca7f73c0ab1c6be6951d under emu. The local emulator build wrapper uses the extracted source instead of git archive.

```bash
mkdir -p bin
lab=repo/study/minram
cp "$lab/env" .
. ./env
make -C kit/BetterCPM-Banked-1.4-cpmsim/runtime/cpmsim/srcsim SIM="$PWD/bin/linear"
bash "$lab/emulator.sh" emu "$PWD/bin/rc2014"
cp -a emu short
python3 "$lab/short.py"
bash "$lab/emulator.sh" short "$PWD/bin/short"
python3 "$lab/prepare.py"
sha256sum -c "$lab/inputs.sha256"
bash "$lab/replay.sh"
```

Compiler-dependent simulator hashes are provenance. Require exact ROM and disk hashes. Run with Python assertions enabled. The short emulator models absent high pages only. The supplied archive includes original and repaired transcripts, a standalone two-file trial patch, and the historical evidence subset needed to run verify.py offline. The full replay includes the 1.4 control failures by design. The laboratory script automates assignment only on temporary copies with newly initialized emulator RAM. Never apply that sequence to a live disk.
