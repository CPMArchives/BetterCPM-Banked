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
outside the selected slice stayed unchanged.
[Command checks and hashes](evidence/banked-hbios-62k/result.json)

## Memory budget

| Address | Bytes | Purpose |
| --- | ---: | --- |
| 0100–F8FF | 63,488 | Transient, crossing the 8000h split |
| F900–FDA9 | 1,194 | Banked common code and data |
| FDAA–FDC9 | 32 | Entry guard and stack |
| FDCA–FDF4 | 43 | Free after installation |
| FDF5–FDFF | 11 | Bank translation routines |
| FE00–FFFF | 512 | Reserved for the HBIOS proxy |

The loader checks the current bank against SYSGET BNKINFO and requests
the application range from SYSGET APPBNKS. It requires at least three
32 KiB banks above the BIOS and below the buffer, auxiliary and user banks.
It uses the first three for the system, transient and resident services.
The loader binds the first bank ID into two common routines before changing
banks. FDF5h reads the current bank at FFE0h and subtracts the base.
FDFBh adds the base and jumps to FFF3h, retaining the caller's return
address. Disk transfers use the current physical bank as the DMA owner.
FFF0h provides console and disk services. BASIC leaves room
for private I/O code at 7800h and a sector buffer at 7C00h.

## Reproduce

Use Udo Munk's z80asm 2.1, cpmtools, Python 3 and the unpacked Banked
1.0.3 and Standard 1.3 RomWBW kits. Run from the repository root with a
fresh output directory.

```sh
python3 -B tools/check_banked_hbios_62k.py /path/to/BetterCPM-Banked-1.0.3 /path/to/BetterCPM-1.3-RomWBW/Host /tmp/Banked-HBIOS-run
```

The harness assembles a temporary source tree and saves a clean image,
three console logs and result.json. Tests write to a separate copy.
The release disks remain unchanged.

## Native RomWBW hd512

The boot unit and slice from SYSGET BOOTINFO become A:. This build
supports one active classic unpartitioned slice. Each slice occupies
16,640 sectors of 512 bytes. The first 256 sectors contain the reserved
tracks. The core starts at relative LBA 64. The CP/M allocation area
starts at LBA 256 and spans 8 MiB, including 512 directory slots in the
first four 4 KiB blocks. The 256-byte allocation vector uses 128 more
common bytes than the floppy build. The TPA remains 62 KiB.

The loader checks sector size and the end of the requested slice against
device capacity. It refuses an MBR signature because partitioned hd1k
requires different geometry. The mapper checks the full track and record
before translating to a slice-relative sector. Writes below LBA 256
are blocked. HBIOS receives the full physical sector including slice base.

The stock RC2014 boots slice 0. The seven-bank test selects 2.4 and
checks the entire prefix and following slice for stray writes. The host
emulator moves the disk from unit 3 to unit 2 and checks the decoy disk.
The test copy adds EDGE.COM and a one-block LAST.DAT in directory slot
511. EDGE reads and rewrites record 65,535 in block 2047. Host checks
verify the changed record and the other 31 records in that block.
The clean image omits both test files. To independently check it, use
the RomWBW 3.6.0 Source/Images/diskdefs in the current directory.

```sh
fsck.cpm -n -f wbw_hd512 Banked-HBIOS.img
cpmls -f wbw_hd512 Banked-HBIOS.img
```

## Limits and next hardware test

The engineering build imports the 800 KiB distribution files, replaces
STAT, INFO and BANKED.TXT, adds BIG and OVER and omits cpmsim's EXIT.
Keep this build on disposable media. Multiple simultaneous mounts, hd1k,
configuration saves, ANSI and general interrupt safety remain unqualified.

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
before selecting disk 2 at the firmware menu. It repeats the same 23
checks across three boots of IDE0. The two-sector EmulatorKit header precedes
the identical raw Banked image. Do not write the .ide container to hardware.
The header, system tracks and space outside A are checked after the test.

Place the rc2014 executable and RCZ80_std.rom alongside the generated
Run-Banked-RC2014.command and Banked-RC2014.ide. Launch the command, type
2 at the firmware menu and press Return. Ctrl-\\ exits. Each launch uses a
temporary disk. Only the qualification harness carries writes across boots.

### Recovery console

Press R during the brief boot prompt or start the launcher with
`--recovery`. The launcher sets a request on a temporary disk copy.
The loader consumes the request in RAM. The installed image stays clean.

On the second boot the test requests recovery, verifies the boot disk
with V, checks the log with L and resumes normal startup with B.
On a third boot a damaged BCST checksum triggers recovery automatically.
The test checks the diagnostic log and uses M to skip STARTUP.SUB,
reach the plain A0> prompt and run the full 62 KiB BIG.COM.
The tests do not measure the manual key window or exercise restart or halt.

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
the banks Banked already uses. Both stock ROMs have the same allocation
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

## Varying the HBIOS application pool

One unchanged Banked image was tested with three RC2014 configurations.
Each successful profile ran 23 checks over three cold boots, including
the 496-record COM, 497-record refusal, STAT MEM with and without paging,
RSX LIST and persistence. The host-backed emulator passed the same checks.

| APP_BNKS | RAM disk | Firmware application IDs | Result |
| ---: | ---: | --- | --- |
| 2 | 288 KiB | 8Ah–8Bh | Refused before loading the system, disk unchanged |
| 3 | 256 KiB | 89h–8Bh | Stock ROM, all three banks used |
| 7 | 128 KiB | 85h–8Bh | System uses 85h–87h, leaving 88h–8Bh outside the core |

The seven-bank build leaves 128 KiB for future clients. STAT MEM reports
the total pool. No extended-memory allocator or task switcher is present.

To repeat the profile tests, extract Source/HBIOS, Source/ver.inc and
Tools/unix/uz80as from the 3.6.0 package. Build uz80as with make in its
directory. Append these options to the RC2014 qualification command.

```sh
--romwbw-tree "$ROMWBW" --uz80as "$ROMWBW/Tools/unix/uz80as/uz80as"
```

The harness reassembles the HBIOS ROM bank with APP_BNKS set after the
standard configuration include. It recalculates the bank checksum and
retains the release loader and ROM disk. The three-bank rebuild must match
the entire stock ROM byte for byte before either alternate profile runs.
Both alternate ROMs are temporary test inputs. No physical board was flashed.
