# Banked shell media with CONFIG file associations

Use the normal optional shell media builder with the associations flag. A new output directory is required.

```sh
python3 -B tools/build_banked_shells.py "$SEED" "$OUTPUT" --associations --rom "$ROM"
```

SEED is the extracted 1.0.3 kit containing disks and source. ROM is the stock RCZ80_std 3.6.0 firmware used for identification. Omit the ROM option for cpmsim alone. The builder requires Git, Python 3 with assertions, cpmtools and Udo Munk's Z80/8080 macro assembler. The ROM and the original DRI reference are external inputs.

The build first stages a private tree. The association layout is applied before the existing platform and 63K changes. All loader hooks, CONFIG options, command help and ECP.COM are assembled or generated from source. Disk readback verifies that both cpmsim layouts and the optional dual RomWBW image contain the same resolver and include CONFIG and HELP support. The default shell build remains separate. Use the complete system image. Mixing files from an older system can break the private dispatch convention.

See [the command guide](../../docs/user/ASSOCIATIONS.md) for examples.

## Integration contract

The command processor completes native lookup before invoking A0:ECP.COM on a miss. It saves the caller's user number even for explicit suffixes that bypass native file lookup. The transient uses the configured PATH bridge, returns an effective command and exits. A private selector 238 reply with bit seven set and a count from 1 to 123 carries a mode, drive and user at offsets 124–126. Byte FFh is reserved for a handled command. The replacement cannot request a second resolver pass. This protocol is internal to the matched build.

The shell reader records the identity of the transient before the launch stub reuses 1C00h–1DFFh. The association image is stored separately at the slot for 3700h. CRC verification precedes execution. The warm path restores the caller before the shell uses the scratch space again. Queue interception applies only while a handler owns the stage. A separate state preserves cleanup responsibility during publication while bypassing redirection. The three-level shell service and its interrupted-registration cleanup are the ones from the shell branch.

| Protected range | Purpose |
|---|---|
| 1798h–17BFh | Association reply decoder |
| 05E8h–05F4h | Private selector dispatch |
| 0580h–05E7h | Successful queue mutation observer |
| 07C4h–07E1h | Queue admission |
| 07E2h–07F2h | Refusal and return |
| 41EBh–41FDh | Session charge |
| 5861h–587Fh | Queue diagnostics |
| 11B8h–11FFh | 72-byte shell reader |
| 1C00h–1DFFh | Sequential shell or association overlay |
| 4900h–496Ch | Launch stub with six bytes spare |
| 496Dh–4990h | Loader FCB |
| 4991h–4A37h | 167-byte ECP dispatch |
| 4A38h–4AFFh | Private file workspace |
| 4B80h–4BEFh | 112-byte reply handler |
| 4BF0h–4BF3h | Mode, drive, user and ownership |
| 4ED0h–4EF9h | Shell session accounting and recovery |

The combined display profile needs the path bridge through 1BFCh and system code up to the 0540h boundary. The decoder follows the two 64-byte prompt buffers. Do not allocate the live MMS warm stub at 12F4h or the dispatch at 13E8h. Activation writes both after static linking.
Run the layout checks again when changing the system or the reply format.

Activation of the optional association profile adds a disk lookup for otherwise unresolved commands. No change to the fixed MMS code or common program boundary is needed. The implementation assumes sequential command execution. The hybrid ECP allowance belongs to the shell session. A helper failure cancels pending work. Successful A0 queue mutations invalidate the predicted record count, including replacement by an unmodified SUBMIT. Concurrent task switching requires separate integration.

## Reproduction

Set ECP_PLATFORM to a fixture root with Banked-linear/cpmsim, RC2014/rc2014-usb and RC2014/RCZ80_std.rom. Use disposable emulated media only. The 63K RomWBW test detaches the simulated RAM disk before activating MMS. This can overwrite the contents of MD0.

```sh
python3 -B tools/assoc13/qualify.py "$SEED" "$DRI_SUBMIT" "$WORK"
for k in 62 63; do
    for platform in cpmsim romwbw; do
        python3 -B tools/assoc13/media.py "$OUTPUT" "$WORK/$platform$k" "$platform" "$k"
        python3 -B tools/assoc13/media.py "$OUTPUT" "$WORK/s$platform$k" "$platform" "$k" --session --dri "$DRI_SUBMIT"
    done
done
```

The first command builds unmodified shell controls alongside the association builds. It verifies the 1,280-byte DRI SUBMIT.COM by digest and makes private test disks. It covers lookup priority, both handler policies, DRI and bundled SUBMIT, maximum programs, Ctrl-C, saved frames, staging conflicts and simulated write errors. The cpmsim clones add cold boots, damaged records and overlays, size limits, occupied registry staging names, a full table and interactive menus. The second command group tests final output media, including the automatic 63K and manual 62K RomWBW paths, with a temporary caller and document. The session run checks the remaining credit after a same-count script replacement, damages the helper on a paused and a pending shell, verifies cancellation after repair, exhausts credit, then repeats a nested maximum-size launch from a fresh prompt. All test additions are confined to private copies.

The fault harness simulates individual failed writes before media changes. No claim is made for power loss, a torn sector, repeated I/O failures or physical hardware. The ZEX mapping tests exercise search order using a substitute handler. No ZEX interpreter is included.
