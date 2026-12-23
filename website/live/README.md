# Try It Live! · BetterCP/M Banked 1.1

Select **Try It Live!** to boot the 63 KiB cpmsim system. At the A0 [ROOT]
prompt, use **BIG** to run a 64,512-byte program. **Boot 62K** starts the
portable layout with its own system disk and 63,488-byte test program.
Each profile starts with an 8 MiB CP/M volume on A:.

## Try a virtual floppy

Select **Mount B:** at an empty prompt or type the first command below.
The browser supplies one writable IBM 3740 floppy named WORK.DSK.

```text
MOUNT B: WORK.DSK
PIP B:=A:BANKED.TXT
MOUNT B: /U
MOUNT B: WORK.DSK /RO
TYPE B:BANKED.TXT
```

Use **Q** to leave HELP, **Space** to continue a paged report and
**Ctrl-K** to recall a command. For a RAM disk, try `CONFIG /SET M RAM`,
then `PIP M:=A:BIG.COM[OV]` and `M:BIG`.

- Close or Escape pauses the machine. Reopen it in this tab to resume.
- Recovery restarts with the current disk images and fresh RAM. Press V
  to verify and B to boot. Remount WORK.DSK after rebooting.
- EXIT halts the machine. Reset disks, changing profiles or reloading
  the page discards all session changes.
- The browser has no access to local image folders or host transfers.
  Use the downloadable simulator for persistent work.

## Implementation and checks

The BetterJOUR/NAL Z80 interpreter in [journal.js](journal.js) implements
cpmsim bank selection, clock reads and the port 163 linear block service.
[console.js](console.js) loads the selected disk on demand and verifies
SHA-256 before boot. Browsers without gzip streams restore the omitted
E5 padding. Both paths reconstruct the exact cpmsim factory disk.

From the repository root, use Python 3 and Node 22 or newer.

```sh
python3 tools/pack_banked_11_live.py build/1.1-rc3/BetterCPM-Banked-1.1-rc3-cpmsim.zip
node tools/check_banked_11_live.mjs
python3 tools/preview_banked_live.py
```

The preview embeds the same scripts and media for offline testing.
Serve the website over HTTPS or localhost for on-demand loading.

Original emulator code is GPL-2.0-or-later. See the [source tree](../../),
[license](../../LICENSE) and [notices](../../NOTICE). Third-party programs
retain their own terms.
