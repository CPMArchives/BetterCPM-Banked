# Independent floppy formats in BetterCP/M Banked

This is a development change for the integrated cpmsim floppy builds.
The released 1.0.3 images predate it.

## Using one drive with several formats

Choose D in CONFIG and enter a letter, unit and six-character format ID,
for example `B 1 MMF045`. The command-line equivalent is

```text
CONFIG /FORMATS
CONFIG /LOGICAL=B /PHYSICAL=1 /FORMAT=MMF045
CONFIG /LOGICAL=C /PHYSICAL=1 /FORMAT="MMI008"
CONFIG /SHOW
```

With a Kaypro 2 disk in unit 1, use `DIR B:`. Close the files, insert
a Montezuma Micro 80-track double-sided data disk and use `DIR C:`.
Each letter selects the format for the disk currently in the drive.
Only one disk can be present. Choosing the wrong letter can corrupt a
disk if you write to it. Before reusing a letter after a media change,
reset the disk system or the affected drives to clear old login state.
CONFIG does not detect swaps, check for open files or exchange host images.
DUP refuses to copy between two letters on the same unit.

All letters A through P and units 0 through 15 are available. Keep the
physical bootstrap accessible. Before moving A, make sure the replacement
contains the commands and startup files you will need, including CONFIG.
In particular, the default DIR command is a transient.

Bindings take effect immediately. Use `CONFIG /SAVE` to keep the map, or
choose S with no other pending settings and enter `*`. The older
`/SAVE C=3 D=2` syntax exchanges **slots** for the next boot. Slot owners
must remain distinct. Physical units in the slots can repeat. To recover
from a bad assignment use M in the recovery console, then save the factory
map from that session. Back up the boot image before changing saved settings.

## Implementation

The integrated floppy build assembles 20 approved profiles from
`metadata/DISK.FDF`. Use `/FORMATS` for the installed IDs. Editing DISK.FDB
does not extend this set. The two 256-byte checksum areas in bank 0
(5500h and 7D00h) give every slot 32 bytes. The 16 existing DPHs retain
their own DPB, geometry and sector IDs. BDOS rebuilds the shared allocation
vector when it changes disk context.

On this profile Function 181 subfunction 4 consumes an 80-byte request.
Byte 0 selects the letter (0–15), byte 1 the unit (0–15) and bytes 2–7
the uppercase format ID. The backend checks the request against the
resident catalogue before publishing the binding. It invalidates direct
BIOS coordinates and resets BDOS disk context. An assigned drive query
returns the slot at byte 67, profile number at 68 (zero for a factory
binding), and six ID bytes at 69–74 for a nonzero profile. Saved bytes
32–63 contain 16 unit/profile pairs indexed by slot. A zero pair keeps
the factory definition. The boot CRC, installation tag and saved-record
CRC protect the core, catalogue identity and saved choices.

The BASIC floppy profile copies the checked mapping code and catalogue
to 7800h–7CFFh before loading the CCP. The RomWBW build uses that space
for HBIOS I/O instead. Its native drives still select slices on the
boot unit, with 16,640 sectors per hd512 slice. A runtime ASSIGN command
and a changeable layer of virtual floppy drives are separate work.

## Reproduction

Use a freshly extracted 1.0.3 kit and an unused output directory.

```sh
python3 -B tools/build_banked_floppies.py build "$KIT" "$OUT"
python3 -B tools/check_banked_floppies.py "$KIT" "$OUT" "$KIT/runtime/cpmsim/cpmsim"
python3 -B tools/check_banked_aliases.py "$KIT" "$OUT/800"
```

The alias test uses disposable images. It checks the menu, malformed edits,
same-unit DUP refusal, media exchanges, directory and file I/O on each
profile, and A–P on unit 1 with distinct formats. It loads a 63,488-byte
program before and after a cold boot, damages the FDF service on the test
copy, verifies isolation and repairs it. See [RomWBW qualification](BANKED-HBIOS-62K.md)
for the separate HBIOS and RC2014 checks.
