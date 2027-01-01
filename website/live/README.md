# Try It Live! · BetterCP/M Banked 1.5.2

The console boots the cpmsim 1.5.2 63K MMS disk. Click inside the frame or
select **Try It Live!** and type a command. The first boot runs A0:VER and
RSX LIST. Use **Expand** for the 80 × 24 console and the session selector.

Use the arrows on each Explore card to move through the examples. The bright dot shows your current page. Select **Try it live**
on that card to focus the right session, then type the commands one line
at a time. Wait for the prompt before entering another line. If you are in
an editor or menu, leave it before starting another example.

- [02] and [05] use the RomWBW storage demo. `ASSIGN /L` lists the IDE
  slice. `MOUNT /HOSTS` finds the FAT12 card, and `MOUNT /DIR SD0:/`
  lists WORK.DSK. This disk image is separate from the cpmsim floppy.
- Other cards use cpmsim 1.5.2 with MMS. **BIG** tests all 64,512 bytes.
  Use the selector to try the ordinary 63K and 62K layouts as well.
- Changing sessions pauses the previous machine and retains its temporary
  disks. Reset affects only the active machine. Reloading the page clears all.
- On [09], `CONFIG /ASSOC TXT C TED` saves an association on the temporary
  disk. Use `CONFIG /ASSOC TXT -` to remove it.
- On [13], the ANSI terminal sends Escape to Banked. Use **Return** to
  close the expanded view. Three Esc presses dismiss both windows and the menu.

## Try the 1.5.2 command environment

Wait for the final prompt after switching sessions, then run `VER /V`
to check the release and TPA. To see the startup banner and INFO again, use **Reset disks**.
This discards changes in the active session. Individual utilities keep their own versions.

- [03] and [07] show how to save and restore locations and definitions separately.
- [14] restores the saved environment with EPOP at A7, then returns to A0 with POP.
- [15] lists CPX extensions and compares the resident DIR with A0:DIR.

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
**Ctrl-K** to recall a command and **Ctrl-J** to move forward. For a RAM disk, try `CONFIG /SET M RAM`,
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
storage demo. The guest runs Banked 1.5.2 ASSIGN, MOUNT and PIP against an HD512
slice and a separate 4 MiB virtual SD card. The adapter implements console
I/O, banking, device queries and sector transfers. It does not include
RomWBW firmware or emulate every RC2014 peripheral.

All four profiles use matched 1.5.2 media. The three cpmsim profiles use
the factory disk selection from the release packer. The RomWBW demo uses
the complete ordinary 63K HD512 profile with the browser HBIOS adapter.

Use the [1.5.2 release](../../docs/releases/BANKED-1.5.2.md) source and
run `tools/ccp15/build.sh` with the verified input kit and a fresh output
directory. Set OUT to that directory. Run these commands from the repository
root with Python 3 and Node 22 or later.

```sh
python3 tools/pack_explore_media.py "$OUT/composed"
node tools/check_banked_13_live.mjs
python3 tools/preview_banked_live.py
```

The packer verifies the [qualified hashes](../../packaging/banked-1.5.2/qualified-images.json)
and writes both encodings without modifying the disks. The cpmsim images
match `factory/{62,63,mms}/drivea.dsk` in the cpmsim ZIP. The RomWBW image
matches `drivers/63-plain/complete.img` in the Slices ZIP.
The console checks each reconstructed disk against its SHA-256 before starting. The tests exercise all 42 examples across 15
cards in sequence with gzip media and from fresh sessions with raw media.
They use the browser guest code with simulated controls.

The preview embeds the same scripts and media for offline testing.
Serve the website over HTTPS or localhost for live use.

Original emulator code is GPL-2.0-or-later. See the [source tree](../../),
[license](../../LICENSE) and [notices](../../NOTICE). Third-party programs
retain their own terms.
