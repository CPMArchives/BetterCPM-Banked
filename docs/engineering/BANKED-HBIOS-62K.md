# Running Banked with a 62 KiB TPA under RomWBW

The Banked 1.0.3 engineering build ran a 63,488-byte transient from disk
under the Apple Silicon romwbw_emu 1.51 host with RomWBW 3.5.1 emu_avw.
The emulator runs Z80 code and implements hardware services on the host.
This establishes feasibility for this configuration. Physical hardware,
including the Easy Z80, still needs independent qualification.

## Results

Two cold boots each ran BIG.COM twice, rejected the 497-record OVER.COM,
reported NDR 2.0 and 62K in RSX LIST, and returned to the ROOT prompt.
STAT MEM showed the proxy reservation. PIP copied two full 128-byte
records on the first boot. TYPE retrieved the file on both boots and host
extraction verified both records byte for byte. The system area and data
outside the embedded disk stayed unchanged.
[Command checks and hashes](evidence/banked-hbios-62k/result.json)

## Memory budget

| Address | Bytes | Purpose |
| --- | ---: | --- |
| 0100–F8FF | 63,488 | Transient, crossing the 8000h split |
| F900–FD4B | 1,100 | Banked common code and data |
| FD4C–FD6B | 32 | Entry guard and stack |
| FD6C–FDFF | 148 | Free after installation |
| FE00–FFFF | 512 | Reserved for the HBIOS proxy |

The installer checks the firmware's application bank allocation (89h–8Bh)
and initial bank (8Eh). Gates use FFF3h for mapping and FFE0h for the
current bank. FFF0h provides console and disk services. BASIC leaves room
for private I/O code at 7800h and a sector buffer at 7C00h.

## Reproduce

Use Udo Munk's z80asm 2.1, cpmtools, Python 3 and the unpacked Banked
1.0.3 and Standard 1.3 RomWBW kits. Run from the repository root with a
fresh output directory.

```sh
python3 -B tools/check_banked_hbios_62k.py /path/to/BetterCPM-Banked-1.0.3 /path/to/BetterCPM-1.3-RomWBW/Host /tmp/Banked-HBIOS-run
```

The harness assembles a temporary source tree and saves a clean image,
two console logs and result.json. Tests write to a separate copy.
The release disks remain unchanged.

## Limits and next hardware test

The loader obtains the boot unit through SYSGET BOOTINFO and checks
slice zero, 512-byte blocks and capacity for the embedded drive before
loading the private driver. All reads and writes use that unit. The test
boots unit 3 first, then moves the image to unit 2 for the persistence
check and verifies that the other disk remains byte-identical each time.
The application bank IDs and initial bank are still firmware-specific.
 The engineering image embeds one
800 KiB A drive at LBA 64. It uses reserved sectors for startup and a
private read-modify-write buffer for 512-byte sectors. Keep this image
off existing media. The fixture replaces STAT and the introductory text,
adds BIG and OVER and removes CR, UNCR, TED and EXIT for space.
Recovery timing, configuration saves, other devices, ANSI and interrupt
operation remain outside this test.

Before using a physical board, capture the ROM version and boot inventory,
check bank IDs, split, proxy, stack and disk unit, and adapt the loader to
the actual allocation. Repeat the boundary and persistence tests on
disposable media, then test interrupt handling and real device timing.
