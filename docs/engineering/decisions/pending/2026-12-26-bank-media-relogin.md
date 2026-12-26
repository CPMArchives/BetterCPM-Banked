# Require explicit media handoff and fresh file state

Subject: BetterCP/M Banked storage assurance, AS-12 through AS-14
Category: Media identity and recovery
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026 · Implementer documentation and regression work under the corrective campaign. No new device interface or acceptance of residual risk.

## Context

CPMArchives/BetterCPM#827 tracks an unsupported change behind a live device. Changing ABC.DAT to ABB.DAT while moving its first block from 3 to 4 leaves the directory sum unchanged. An open using a fresh file control block can read the new file while the allocator still treats its block as free. The controlled no-reset case reproduced duplicate allocation and overwrite on disposable CCS copies with Standard and both Banked profiles.

## Decision

Document the existing operating procedure and keep the reset cases as a regression. Close files and use the device's supported media-change procedure. For a supported change use a whole disk-system reset or select a different drive, reset the affected drives, and reselect the target. Recreate file control blocks. Keep external modification of mounted media unsupported. On unexpected change stop writing and preserve a copy for recovery.

## Alternatives

Checking a directory listing or the current checksum misses the reproduced case. A stronger checksum still misses data-only changes and would add work on each validation. Rebuilding allocation on every write costs a directory scan and leaves outstanding file state unresolved. A provider generation counter can distinguish announced replacements cheaply, but only if the provider observes each change and invalidates aliases and cached state before further I/O. Defer new interfaces pending a provider contract and measurements of memory use and latency. No compatibility or TPA change is required for the documented procedure.

## Reason

The supported handoff can be tested now. No general notification mechanism was demonstrated for physical disks, writable host files and firmware slices. A successful reset does not recover an already overwritten block.

## Consequences

The operator must coordinate external writers. File close cannot guarantee a physical flush on every device. Interrupted replacements can leave partial files. Preserve working and backup copies until verified. Reconsider device notification when a provider can demonstrate a supported replacement that escapes the existing handoff or when live exchange becomes a requirement.

## Evidence

Run tools/test_media_relogin.py with the cpmsim executable and matching boot disk. Add --banked for Banked. The disposable fixture checks Function 13 and Function 37 with mask 0002h after selecting A. Each uses a fresh FCB, creates AFTER.DAT with Function 22, writes with Function 40 and closes with Function 16. It compares the complete image, including the guard file and block zero fill, then cold reads all three data files.

Banked 1.1 and the combined cpmsim candidates passed both reset sequences at 62K and 63K. Combined storage builds used #45, #46, #48 and #49 as candidate sources. Mounted IBM, CCS and MM800 images preserved the old mapping after refused changes. An initial sibling check used two aliases of one physical unit. CONFIG /SHOW identified the inactive alias. Repeating on distinct devices passed six mount groups. Separate alias controls verified that only the selected binding was active in all six cases.

The RomWBW comparison against EDR-0580 covered native standalone, HD1K and HD512 Combo slices, both Combo IDE0 FAT16 partitions, SD0 FAT12, FAT16 and FAT32 and USB0 FAT16 at both TPAs. All 18 emulator groups passed, including cold reads and exact raw checks. The replay verifier checked 612 writes and rejected five deliberately changed evidence copies. The negative controls covered original and final native contents, a write outside the target, FAT metadata and slack. These trials cover managed media transitions only.

Shared totals across both editions, counted once. Combined cpmsim builds passed 90 interruption cases, six additional data or allocation cuts and three partial multi-extent Delete recoveries. RomWBW added eight interruption and Close controls on native HD512 and SD0 FAT16. Across cpmsim and RomWBW all 132 random reads at or beyond the sampled EOF returned 01h. All 44 forced reuse trials recovered the exact 384 blocks in aggregate. Ten cpmsim and four RomWBW utility workflows passed cold verification. Replays used private build scaffolding and the AS-12, AS-13 and AS-14 fixtures. Only the media reset probe is included here. Hardware, torn writes, independent build reproduction and release signoff remain open.
