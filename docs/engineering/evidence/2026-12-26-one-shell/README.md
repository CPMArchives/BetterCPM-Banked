# One RSX for nested shells and a full command line

26 December 2026 · BetterCP/M Banked 1.1 · isolated emulator study

One large Bank 2 RSX can carry the stack and the separately published command. It saves one admission and 256 allocated bytes relative to [the two-service experiment](https://github.com/CPMArchives/BetterCPM-Banked/pull/30). This requires an explicit trial use of the large allocation's tail and a small experimental RSX manager change for copy protection. The public 1.1 SDK promises only 128 writable bytes.

## Layout choices

| Quantity | Two services, prior study | Single, plain | Single, packed |
|---|---:|---:|---:|
| Bank 2 allocation | 1,024 | 768 | 768 |
| Admission ordinals on first load | 2 | 1 | 1 |
| Frame count × bytes | 3 × 36 | 3 × 36 | 4 × 36 |
| Header reserved | 16 | 16 | 2 |
| Physical command text | 125 | 125 | 110 |
| Maximum printable line | 125 | 125 | 125 |
| Service machine code | 201 + 49 | 263 | 315 |
| CCP acquisition hook | 233 | 205 | 205 |
| Extra common or TPA bytes | 0 | 0 | 0 |

The combined service has one Function 182 lookup identity, XONE, one public gate and one relocation. Its 512-byte carrier contains a 76-byte prefix and up to 436 bytes of code. That leaves 173 or 121 code bytes respectively. The 205-byte hook leaves 51 bytes within the previously moved 256-byte CCP buffer region. The manager overlay replaces 67 bytes in place and retargets two short jumps. No extra bank or MMS facility is used.

The loader uses three 256-byte pages per large ordinal. Only the first 128 bytes after the carrier are cleared, copied and compared by the current manager. The experiment treats the final 128 bytes as scratch valid only while the service remains in place. The outermost shell takes a hold before publishing data and releases it after the final pop. Each live byte is written before use. The count and phase are in the managed first half. An idle reload may discard the tail. This cannot support live relocation without a new preservation contract.

- Plain layout uses offsets 0–15 for the reserved header, 16–123 for frames and 128–252 for text. Two header bytes are used and 14 are available for future metadata. Seven bytes lie outside the reserved areas.
- Packed layout uses offsets 0–1 for control, 2–145 for four frames and 146–255 for text. The first byte carries depth and phase. The second holds either a nibble count during frame entry or a length with a publication flag. Every eighth character occupies the seven high bits of the preceding seven bytes. Fifteen complete groups and five remaining characters take 110 bytes. There is no spare data byte.
- Both variants accept printable ASCII 20h–7Eh in the command line. Frame bytes remain binary. Each fixture supplies an eight-byte basename and 28 distinct test bytes. Return uses the top name with A0 and a fixed resume argument. The packed layout cannot retain the proposed 16-byte session header. Four levels do not establish a production limit.

## Qualification

| Emulator and TPA | Plain three-level chains | Packed four-level chains | Extra simultaneous occupancy trial | Maximum COM runs |
|---|---:|---:|---|---:|
| cpmsim 63 KiB | 5 | 5 | Passed | 18 |
| cpmsim 62 KiB | 5 | 5 | Passed | 18 |
| RC2014 RomWBW 63 KiB automatic | 5 | 5 | Passed | 18 |
| RC2014 RomWBW 62 KiB forced | 5 | 5 | Passed | 18 |

The primary suites run five chains each, covering ordinary invocation, refused active reload, competing SUBMIT and pending work, refused active unload and a fresh chain after successful idle reload. Each also tests a one-level long command held over a maximum program, idle unloading, a separate unmarked RSX copy control and a final maximum COM after removal. All actions after the initiating command run in the guest until the interactive editor returns.

The additional trial has VIEW request TOOLS followed by a pending maximum COM. TOOLS publishes the full 125-character command while all four frames are occupied. A generic state write is refused. The older pending maximum COM runs first. The CCP then decodes the saved line and runs a second maximum COM followed by its mixed-case echo. TOOLS, VIEW, FILES and MENU each verify all 36 bytes before popping. The host checks the release COM file size, guest success markers and VER /V. BIG spans 64,512 bytes at 63 KiB and 63,488 bytes on cpmsim 62 KiB. Forced RomWBW uses the 63,488-byte MAX62.

Across all twelve sessions the verified totals are 44 multi-level chains, 72 maximum COMs and 164 frame comparisons including the eight one-level trials. The guards check overflow, partial and excess frame input, an unacknowledged return, an incomplete line, empty commit, writes after publication, a 126th character and all packing remainders at lengths 118 through 125. Each length is read back byte by byte.

## Manager change and limits

The prior control showed that a reference hold alone allowed generic deferred delivery to replace committed state. In the disposable manager profile, bit 15 of the exported capability mask marks an opt-out from generic copy staging. This bit is experimental. The new SUBMIT path in manager.mac means manager operation 14 (F0h suboperation 7), independent of the CCP batch command. It checks the saved carrier byte at IX+83 before accepting a copy. With a fresh ordinal no copy can be pending for a marked service. The ordinary unmarked control stages and delivers a record successfully. Active reload and removal still use the existing hold check.

This flag cannot be reserved for general use without checking other providers. Other clients could already interpret that bit differently. A production implementation needs an unambiguous versioned feature and a defined allocation lifetime. The service still assumes cooperating clients. It does not bind a frame to loader identity, implement an operator escape, recover abandoned holds or prevent a caller with a valid grant from issuing service operations. Untrusted code, damaged state and physical hardware were not qualified. This is not a drop-in RSX for unmodified 1.1.

The first cpmsim builds stopped at boot because only the core copy of the boot loader carried the revised recovery checksum. The corrected installer updates the execution copy as well. It checks the old core and recovery CRCs, rebuilds both and handles the split fallback recovery sectors and both CCP copies. Factory files remain unchanged.

## Command publication cost

| cpmsim | Prior two-service byte path | Plain | Packed | Packed vs plain |
|---|---:|---:|---:|---:|
| 63 KiB | 262,408 | 293,067 | 306,783 | +4.7% |
| 62 KiB | 313,589 | 344,269 | 357,997 | +4.0% |

Numbers are estimated incremental T-states for 125 writes, publication and two verification reads. They exclude lookup, CCP decoding, reload and the application itself. Each new profile uses three paired 40- and 240-iteration runs, subtracting the median empty-loop slope. The prior figure uses the earlier two-service fixture. Timing was measured only on cpmsim. No wall-clock latency claim follows.

## Next design decision

Use the plain three-level layout as the reference for a general shell interface until the costs of ownership, ticket, abort and recovery metadata are known. Keep the packed layout as a measured option. If the fourth level is required, first identify where that metadata can reside and verify the complete lifecycle. Do not count unused code bytes as writable storage.

## Reproduce

Use the checksum-matched 1.1 cpmsim and Standalone kits, RomWBW 3.6.0 RCZ80_std.rom, local cpmsim 1.1-rc2 executable, RC2014 USB emulator, Udo Munk z80asm 2.1 and cpmtools as in [the native trial](https://github.com/CPMArchives/BetterCPM-Banked/pull/28). Set SHELL_LAB to the fixture root containing repo at 9d3dea7f, bin/cpmsim, bin/rc2014-usb, the ROM and the unpacked kits. Use Python with assertions enabled. Work on three separate disposable copies of this directory. The variant scripts edit sources in place.

1. For four, use the original sources. For three, first run python3 three.py. For overlap, first run python3 overlap.py on an untouched copy.
2. Run python3 build.py in each. Run python3 measure.py in three and four only. Verify with shasum -a 256 -c followed by the corresponding three-SHA256SUMS, four-SHA256SUMS or overlap-SHA256SUMS filename.
3. Run python3 run.py cpmsim 63, python3 run.py cpmsim 62, python3 run.py romwbw 63 and python3 run.py romwbw 62 in each copy. Each command creates a new output directory.
4. Refer to the twelve transcripts and two cost logs. Redraws are separated by newlines, control bytes escaped and trailing whitespace trimmed.
