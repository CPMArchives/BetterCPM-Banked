# Try It Live! · BetterCP/M Banked 1.3.1

The console boots the cpmsim 1.3.1 63K MMS disk. Click inside the frame or
select **Try It Live!** and type a command. The first boot runs VER and
RSX LIST. Use **Expand** for the 80 × 24 console and the session selector.

Use the arrows on each Explore card to move through the examples. The bright dot shows your current page. Select **Try it live**
on that card to focus the right session, then type the commands one line
at a time. Wait for the prompt before entering another line. If you are in
an editor or menu, leave it before starting another example.

- [02] and [05] use the RomWBW storage demo. `ASSIGN /L` lists the IDE
  slice. `MOUNT /HOSTS` finds the FAT12 card, and `MOUNT /DIR SD0:/`
  lists WORK.DSK. This disk image is separate from the cpmsim floppy.
- Other cards use cpmsim 1.3.1 with MMS. **BIG** tests all 64,512 bytes.
  Use the selector to try the original 63K and 62K layouts as well.
- Changing sessions pauses the previous machine and retains its temporary
  disks. Reset affects only the active machine. Reloading the page clears all.
- On [09], `CONFIG /ASSOC TXT C TED` saves an association on the temporary
  disk. Use `CONFIG /ASSOC TXT -` to remove it.
- On [13], the ANSI terminal sends Escape to Banked. Use **Return** to
  close the expanded view. Three Esc presses dismiss both windows and the menu.

## Try a virtual floppy in cpmsim

Select **Mount B:** at an empty prompt or type the first command below.
The browser provides two temporary IBM 3740 images, WORK.DSK and DEMO.DSK.
Use MOUNT B: /U to release the first before mounting the second.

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

- Return restores the inline view. The session keeps running.
  Hiding the browser tab pauses execution until it becomes visible again.
- Recovery restarts with the current disk images and fresh RAM. Press V
  to verify and B to boot. Remount WORK.DSK after rebooting.
- EXIT halts cpmsim. Select **Reset disks** to start fresh.
- The browser has no access to local image folders or host transfers.
  Use the downloadable simulator for persistent work.

## Implementation and checks

The BetterJOUR/NAL Z80 interpreter in [journal.js](journal.js) implements
cpmsim bank selection, clock reads and the port 163 linear block service.
[console.js](console.js) loads the initial disk at page load and additional profiles on request and verifies
SHA-256 before boot. Browsers without gzip streams restore the omitted
E5 padding. Both paths reconstruct identical disk bytes.

[romwbw.js](romwbw.js) supplies a subset of HBIOS services for the Z80
storage demo. The guest runs Banked 1.3.1 ASSIGN, MOUNT and PIP against an HD512
slice and a separate 4 MiB virtual SD card. The adapter implements console
I/O, banking, device queries and sector transfers. It does not include
RomWBW firmware or emulate every RC2014 peripheral.

The four disk pairs are checked in. To reproduce the two additional pairs,
run `python3 tools/pack_explore_media.py` with the 1.3.1 cpmsim ZIP
and the 1.3.1 plain 63K RC2014 HD512 disk.img followed by the matching MMS demonstration disk as arguments. The packer
checks both input digests and retains the storage utilities and boot files
on the demo slice. The MMS demo retains the expanded STAT.COM built by applying the STAT source changes in 7427b3a1 (src/banked/mms and tools/banked_mms.py) to the 1.3.1 source before building the enabled disk for the memory examples. The downloadable kits are unchanged.

From the repository root, use Python 3 and Node 22 or newer.

```sh
python3 tools/pack_banked_13_live.py build/1.3.1/BetterCPM-Banked-1.3.1-cpmsim.zip
node tools/check_banked_13_live.mjs
python3 tools/preview_banked_live.py
```

The tests read the command blocks from the 13 cards. They exercise all 37 examples in sequence with gzip media and from fresh sessions with raw media. They use the browser guest code with simulated controls.

The preview embeds the same scripts and media for offline testing.
Serve the website over HTTPS or localhost for live use.

Original emulator code is GPL-2.0-or-later. See the [source tree](../../),
[license](../../LICENSE) and [notices](../../NOTICE). Third-party programs
retain their own terms.
