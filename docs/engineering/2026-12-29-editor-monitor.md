# Moving editor and monitor work into Bank 2

29 December 2026 · BetterCP/M Banked · Experimental follow-up to [PR 119](https://github.com/CPMArchives/BetterCPM-Banked/pull/119)

**The test allocation grew from 320 to 1,384 bytes in Bank 0.** This recovers another 1,064 bytes, with a largest contiguous span of 553 bytes. That is about 16% of the original 8,704-byte slot in five pieces. The slot on disk remains fixed. No additional bank or permanent TPA reservation is required.

## Placement and ownership

| Bank 0 inclusive range | Bytes | Previous use |
|---|---:|---|
| 218Dh–2306h | 378 | Character, cursor and word operations |
| 233Bh–236Dh | 51 | Tail of word deletion and backspace |
| 2636h–2687h | 82 | Monitor dispatcher and command table |
| 288Ah–2AB2h | 553 | PEEK, display formatting and POKE |
| 3990h–3ACFh | 320 | Previously recovered variable code |
| **Total** | **1,384** | **Five separate allocations** |

The diagnostic fills each span with an ascending sequence starting at zero. Each B2STAT verifies and complements every byte. A successful second invocation requires the changed sequence to survive. As an independent check on the diagnostic, a disposable cpmsim boot for each range deliberately changes its final byte and recomputes the package checksum. All five invocations reported damage. These are volatile test allocations. No product allocator owns them. They cannot be assumed to survive a CCP reload or cold restart.

The Bank 2 editor owns decoding, insert, overwrite, deletion and word motion. Bank 0 still reads the console, draws the prompt and cursor, manages history and performs line completion. The history operand patch sites remain intact. The editor can run while the general service gateway is suspended, so it uses a separate saved SP and private stack top at 2E50h. The command stack starts at 2EB0h. The paired editor entry at 38A0h replaces the former checker. The new checker occupies part of the old keyboard decoder at 20DCh. No new checker or gate bytes count toward the five ranges.

Bank 2 selects monitor commands and owns PEEK and POKE parsing and display. Every monitor entry still retires the CPX chain through 16F5h. The new handlers call the original Bank 0 application-memory access routines. GET, SAVE, JUMP and GO retain their original handlers. The study did not move disk I/O, transient loading, CPX reconstruction or the low-level application-bank copy routines. The previous split host's sidecar and recovery limitations still apply.

## Where the time goes

On successful expansion the dispatcher publishes just the counted text. After uppercasing it checks the command word before importing the entire variable directory a second time. Only VAR and ALIAS need that second import. The editor initially copied the line both ways on every key. The optional `--append` path checks for a printable character at the current end of a non-full line. It publishes only the new byte, count and cursor state. Other keys retain the full path. This costs 69 additional bytes in Bank 2 and leaves all five Bank 0 allocations intact. Cross-bank copies still switch per byte. A true block transfer remains open.

Representative plain 63K cpmsim observations, in Z80 T-states. Each column is a separate guest. The matched control has the same experimental service and CPX lifecycle changes as the relocated builds but the original Bank 0 host. The release uses a different DIR, so that comparison is omitted.

| Measurement | 1.3.1 release | Matched control | PR 119 | Relocated | With append |
|---|---:|---:|---:|---:|---:|
| Type ECHO plus a space and 26 letters | 2,617,913 | 2,618,855 | 2,618,384 | 2,736,551 | 2,657,933 |
| Enter on that line | 1,480,630 | 1,480,834 | 1,668,498 | 1,586,733 | 1,586,840 |
| Enter on POKE 100 41 42 | 1,411,286 | 1,411,577 | 1,807,669 | 1,520,161 | 1,520,268 |
| Enter on VAR TEST=Works | 1,419,552 | 1,419,756 | 1,814,722 | 1,730,250 | 1,730,357 |
| Enter on DIR /VER | — | 10,812,769 | 11,209,129 | 10,914,292 | 10,914,399 |

The longer ECHO line took about 1.5% more typing time with the append option than on the release, compared with 4.5% more for the first relocated editor. Including Enter, the optional path cost 146,230 extra T-states relative to the release, about 37 ms at a hypothetical 4 MHz. The more significant remaining cost is variable handling. The matched VAR command still costs about 22% extra after Enter. This suggests examining the PDS copy next.

The [observer](../../tools/studies/ccponly/keys.h) reads the emulator counter on an accepted nonzero key at 20D8h until the next input poll at 20CEh in Bank 0. This includes rendering and the next prompt, excludes idle waits between keys and counts bank changes over the same interval. The instrument also checks actual entry at 3600h for the editor and 4600h for the monitor. The [evidence](evidence/editor-monitor.json) arrays give editing T-states, Enter T-states and total mapping changes in that order. Single samples include small pacing differences. No RomWBW timing or physical hardware performance is inferred.

## Qualification scope

The primary relocated build and the optional append build are distinct. Both use the PR 119 lifecycle profile. The cpmsim and RomWBW controls cover plain 63K, active MMS 63K and the 62K fallback. The monitor and editor changes are wholly within the CCP slot and its second file. Baseline resident MMS remains 512 bytes on cpmsim and 506 on RomWBW. The six profiles retain their 64,512 or 63,488 byte program areas.

The primary build exercises the legacy CPX and monitor suite, mixed seven-slot admission, replacement and rollback, cooperating CPX state with nested shells, maximum COM return paths and CPX size boundaries. Both editors exercise cursor movement, insert and overwrite, character and word deletion, history recall, variables, POKE, PEEK and resident DIR. The 127-character limit and rejection of the next byte were checked on cpmsim for both. Only the primary build ran the broader regression matrix. No new simultaneous state-provider and seven-free-slot claim is made.

Initial RomWBW terminal runs inserted a character after Ctrl-V. The same result occurred with the matched Bank 0 host. Adding delay alone did not restore overwrite. Clearing host PTY extended input processing allowed Ctrl-V to reach the editor. The guest was unchanged. Tests wait for redraws before sending control keys. Some contended host runs used a 360-second minimum wait for terminal output.

Keep this as an experimental split. Interrupt delivery during switching, stack high-water limits, recovery, the full deployment path and hardware behavior remain open. The additional 1,064 bytes do not establish several KiB of contiguous growth space. Compare PDS copy reduction with further movement of history and display code before reserving any recovered range.

## Reproduction

Use the inputs in the [PR 119 procedure](2026-12-29-split-ccp.md). Keep its lifecycle source images in R/profile and the earlier linked images in R/life. Run the original linker at [ae42784a](https://github.com/CPMArchives/BetterCPM-Banked/tree/ae42784a5aab13675973036c8c3025720b90732f) for R/life. The current study linker produces R/out and R/opt. Use a fresh absolute scratch path R, the unmodified Banked 1.3.1 cpmsim package directory RELEASE, and the exported LAB, OLD and PROVIDER paths from the earlier procedure. Run on disposable copies only.

```bash
set -eu
p=tools/studies/ccponly
mkdir -p "$R/stock/plain/disks" "$R/stock/enabled/disks" "$R/stock/enabled/62/disks"
cp "$RELEASE/factory/63/drivea.dsk" "$R/stock/plain/disks"
cp "$RELEASE/factory/mms/drivea.dsk" "$R/stock/enabled/disks"
cp "$RELEASE/factory/62/drivea.dsk" "$R/stock/enabled/62/disks"
python3 -B "$p/instrument_keys.py" "$RELEASE/runtime" "$R/timed"
export SIM="$R/timed/cpmsim/timed-ccp"
bash "$p/editor_matrix.sh"
```

The published matrix driver runs sequentially to reduce host contention. Independent guest copies were used concurrently in the original campaign. The factory-derived observer binary was rebuilt identically. Rebuilding both sets of linked images reproduced all bytes.
