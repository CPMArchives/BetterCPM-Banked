# Try It Live! • BetterCP/M Banked 1.0.3

Select **Try It Live!** on the [Banked website](https://cpmarchives.github.io/BetterCPM-Banked/). Enter commands at A0 [ROOT], or use a shortcut with an empty command line. Try `VER`, `STAT MEM /PAUSE`, `RSX LIST`, `DIR *.COM` and `SUBMIT ASK`. For a file copy, select `H0:`, enter `PIP NOTES.TXT=A0:DASM.TXT` and then `DIR`.

- Close or Escape pauses the session. Reopen it in the same tab to resume.
- Recovery restarts the machine with your current temporary disks. Use V to verify, L for the log, M for a minimal boot or B for normal boot.
- EXIT halts the machine. Reset disks restores the original images. Reloading or leaving the page also loses changes.
- This is the BASIC console with ABI2, an 8000h split, three private banks and a 62 KiB TPA. It has limited ANSI support for cursor placement and erasure. Use the downloadable kit for persistent work, full terminal testing, host transfers and other disk sizes.

## Implementation and source

[journal.js](journal.js) uses the BetterJOUR/NAL Z80 interpreter and cpmsim memory and disk functions from *At the Prompt 02 — You Mean I Can Do That With DIR?*. The browser adapter adds RTC80 reads for TIME and bounds DMA at 64 KiB. [console.js](console.js) adapts the Journal keyboard and terminal session to Banked. The emulator and media load on demand. Commands and disk writes stay in memory in this tab.

The [complete 1.0.3 distribution](https://github.com/CPMArchives/BetterCPM-Banked/releases/download/v1.0.3/BetterCPM-Banked-1.0.3.zip) includes corresponding sources, manuals and license notices. See also [the release source tree](https://github.com/CPMArchives/BetterCPM-Banked/tree/v1.0.3), [license](../../LICENSE) and [notices](../../NOTICE). Original emulator code is GPL-2.0-or-later. Third-party programs retain their own terms.

## Rebuild and check

From the repository root run `python3 tools/pack_live.py /path/to/BetterCPM-Banked-1.0.3.zip`. The packer checks the published ZIP and the 800 KiB A disk against its inventory, then creates the same fifteen blank work drives as the launcher. The gzip payload consists of sixteen little-endian 32-bit lengths followed by the exact physical images in a–p order. The browser checks the uncompressed SHA-256 before boot. Serve website/ over HTTPS or localhost in a modern browser. If gzip streams are unavailable, the adapter loads the original A image, creates the blank drives and verifies the same digest.

For the CPU smoke test, load journal.js and [check_live.js](../../tools/check_live.js) in the same JavaScript context with a fresh array named `disks` containing these sixteen Uint8Arrays. The script throws on failure and returns run counters in `report`. It exercises startup, application loading, time, cross-drive I/O, batch input and CPU halt.
