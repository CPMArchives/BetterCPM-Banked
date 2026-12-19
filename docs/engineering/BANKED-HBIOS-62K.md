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

## RC2014 with stock RomWBW firmware

The second test uses [EmulatorKit](https://github.com/EtchedPixels/EmulatorKit/tree/b145b9003d94af73f92cca7f73c0ab1c6be6951d)
and Binary/RCZ80_std.rom from the [RomWBW 3.6.0 package](https://github.com/wwarthen/RomWBW/releases/tag/v3.6.0).
The unmodified ROM reports an RCBus Z80 at 7.372 MHz with 512 KiB each of
ROM and RAM, a Z2 MMU, IM1, an ACIA at 80h and IDE at 10h. Fast mode
runs without real-time pacing. This is the standard RC2014 configuration.
The Easy Z80 uses different peripherals and needs its own qualification.

Pass both extra options to the build command above to run both suites.

```sh
python3 -B tools/check_banked_hbios_62k.py "$KIT" "$HOST" "$OUT" \
  --rc2014 "$EMULATORKIT/rc2014" --rc-rom "$ROMWBW/Binary/RCZ80_std.rom"
```

The RC2014 suite checks ROM verification, ACIA detection and IDE capacity
before selecting disk 2 at the firmware menu. It repeats the same 17
checks across two boots of IDE0. The two-sector EmulatorKit header precedes
the identical raw Banked image. Do not write the .ide container to hardware.
The header, system tracks and space outside A are checked after the test.

Place the rc2014 executable and RCZ80_std.rom alongside the generated
Run-Banked-RC2014.command and Banked-RC2014.ide. Launch the command, type
2 at the firmware menu and press Return. Ctrl-\\ exits. Each launch uses a
temporary disk. Only the qualification harness carries writes across boots.

### Serial interrupt handling

The initial build printed the prompt but could not receive keystrokes.
The stock ACIA driver fills its receive queue through IM1. Banked starts
with interrupts masked and reuses location 0038h in the private system bank.
The loader copies the firmware's four-byte IM1 dispatch instruction from
the user bank. The private I/O wrapper installs it temporarily, enables
interrupts during the HBIOS call, masks them on return and restores the
original bytes before returning to Banked. The vector is absent on the
host-backed profile. No common RAM was added. Serial input was paced.
Continuous high-speed input, arbitrary interrupt-enabled applications,
physical bus timing and other firmware profiles remain unqualified.

## Interpreting STAT MEM

STAT queries SYSGET MEMINFO (F8F1h) for installed RAM banks and SYSGET
APPBNKS (F8F5h) for the application pool at runtime. The pool size includes
the banks Banked already uses. Both tested ROMs have the same allocation
bytes at 01D8h–01E1h. The roles below follow RomWBW 3.6.0 Source/HBIOS/std.asm.

| Bank IDs | Role |
| --- | --- |
| 80h | HBIOS |
| 81h–88h | RAM disk |
| 89h–8Bh | Banked system, transient and resident services respectively |
| 8Ch | OS buffers, including CP/M 3 |
| 8Dh | Auxiliary OS bank |
| 8Eh | Default user bank and initial disk loader |
| 8Fh | Common upper 32 KiB |

These are firmware assignments. They do not establish continuous occupancy
or permission to reuse an OS bank. The three private banks and common bank
account for the 128 KiB mapped by Banked. The ROM disk is separate.
