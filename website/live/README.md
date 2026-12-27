# Try It Live! · BetterCP/M Banked 1.3

The inline console boots the 63 KiB cpmsim system and runs VER and RSX LIST.
Click the title or **Try It Live!** to focus the inline console. The Explore
shortcuts return to that same prompt. Select **Expand** for a larger view
and the disk controls. At the A0 [ROOT] prompt, use **BIG** to run a 64,512-byte program. **Boot 62K** starts the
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

- Return or Escape restores the inline view. The session keeps running.
  Hiding the browser tab pauses execution until it becomes visible again.
- Recovery restarts with the current disk images and fresh RAM. Press V
  to verify and B to boot. Remount WORK.DSK after rebooting.
- EXIT halts the machine. Reset disks, changing profiles or reloading
  the page discards all session changes.
- The browser has no access to local image folders or host transfers.
  Use the downloadable simulator for persistent work.

## Implementation and checks

The BetterJOUR/NAL Z80 interpreter in [journal.js](journal.js) implements
cpmsim bank selection, clock reads and the port 163 linear block service.
[console.js](console.js) loads the initial disk at page load and the other profile on request and verifies
SHA-256 before boot. Browsers without gzip streams restore the omitted
E5 padding. Both paths reconstruct the exact cpmsim factory disk.

From the repository root, use Python 3 and Node 22 or newer.

```sh
python3 tools/pack_banked_13_live.py build/1.3/BetterCPM-Banked-1.3-cpmsim.zip
node tools/check_banked_13_live.mjs
python3 tools/preview_banked_live.py
```

The preview embeds the same scripts and media for offline testing.
Serve the website over HTTPS or localhost for live use.

Original emulator code is GPL-2.0-or-later. See the [source tree](../../),
[license](../../LICENSE) and [notices](../../NOTICE). Third-party programs
retain their own terms.
