# Banked 1.0.3 memory portability audit

19 December 2026 · BASIC, NDR ABI 2 · IMSAI Z80 and RC2014

**Keep the 62 KiB TPA on both targets.** The release gateway with target-specific
switching ran on both emulators. The program area remains 0100h–F8FFh, exactly
496 CP/M records. This establishes feasibility for the gateway. Full OS boot,
disk-backed program loading and physical hardware qualification remain open.

## Memory budget

| Profile | Private per bank | Shared | RAM for three banks plus shared | Private + shared TPA bytes | Common gateway and data | First byte after 32-byte entry area | Bytes left to 10000h |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cpmsim release | 32 KiB | 32 KiB | 128 KiB | 32,512 + 30,976 | 1,023 | FD1Fh | 737 |
| IMSAI Z80 | 48 KiB | 16 KiB | 160 KiB | 48,896 + 14,592 | 1,023 | FD1Fh | 737 |
| RC2014 direct paging | 32 KiB | 32 KiB | 128 KiB | 32,512 + 30,976 | 1,171 | FDB3h | 589 |

These RAM figures count the pages in use. The emulators have additional RAM.
Bank 0 holds the system, bank 1 the application and bank 2 resident services.
Changing the split moves the boundary *within* the TPA. All shared addresses
below F900h belong to the application while it runs. In particular the bridge
at C000h, its D100h staging copy and the monitor's C000h scratch cannot become
resident allocations. Keep the public BDOS gate at F900h, BIOS at F903h and
warm entry at F906h. Preserve the page-zero vectors, the range check before
GET/PUT, the 128-byte window, the eight-byte exchange stack and the entry guard.
The figures apply to ABI 2. ABI 1 incurs another 256 bytes in the current builder.

## Where cpmsim enters the build

The [layout check](../../tools/check_banked_platform_layout.py) counts 31 emitted
immediate I/O instructions for decimal ports 20–23 in the 800 KiB build.
These are static sites, including expanded macros. The release disk matches
the rebuilt common, OS continuation, provider continuation and bridge hashes.

| Generated unit | IN / OUT | Required change |
| --- | ---: | --- |
| [system](../../src/banked/system.mac), [initialization](../../src/banked/mmu-init.inc), [retry](../../src/banked/mmu-retry.inc) | 5 / 3 | Replace port 20 bank allocation/count, 22 split setup/query, 21 selected bank and 23 common protection with a platform cold-entry and retry contract. Preserve WARMKIT. |
| [bridge](../../src/banked/bridge.mac) | 0 / 2 | Install the bank 2 payload from shared RAM and restore bank 0 without using a private stack across a switch. |
| [gates](../../src/banked/gates.mac) | 5 / 13 | Replace the MMU macros and literal instructions on dispatch, callbacks, MOVEBYTES, cold/warm entry and abort. Preserve AF, live pointers, SP and provenance checks. |
| [manager](../../src/banked/manager.mac) | 1 / 0 | Verify bank 0 before RSX operations. Preserve the separate bank 2 transfer path via MOVEBYTES. |
| [recovery-return](../../src/banked/recovery-return.mac) | 1 / 0 | Establish a known system mapping before touching the recovery state. Reject a wrong caller. |
| [memquery](../../src/banked/memquery.mac) | 1 / 0 | Keep both build identifiers checked. Report the validated split from the selected profile so STAT MEM remains truthful. |

The historical [routes trial](../../src/banked/routes.mac) also initializes cpmsim
directly. Keep it clearly scoped as a cpmsim fixture. The [builder](../../tools/build_banked.py)
expands includes and the [module builder](../../tools/build_banked_modules.py)
rewrites the bridge and kernel. Audit emitted listings as well as the assembly files.

## Changes to implement

1. **Select a memory profile at build time.** Describe private and fixed regions,
   logical-to-physical bank mapping, reserved firmware pages, selector readback,
   boot overlay control, interrupt policy and disk DMA visibility. Replace the
   hard-coded three-bank full-RAM inventory with validated intervals. Report
   installed, assigned, reserved and spare RAM separately. Reject overlap,
   aliasing, an unwritable common stack or a hole anywhere in the TPA.
2. **Keep the hot path in common assembly.** Generate switch and current-bank
   operations inline. A generic CALL can put a return address on a stack that
   disappears on the next OUT. Separate cold mapping from warm re-entry.
   Check distinct scratch locations in each bank before initial installation.
   Restore them after probing. Never destructively re-probe live RSX or CCP
   state on warm boot. Retain the cpmsim implementation as a regression target.
3. **Check both installation and runtime intervals.** In the release, the common
   image stages at 2800h–2BFEh. Only one byte separates it from the saved-map
   slot at 2C00h. The larger RC2014 image ends at 2C92h and overlaps 147 bytes.
   The unmodified builder rejected it. Moving the saved-map staging slot to
   2E00h–2EFFh in a disposable build passed the link checks. Keep the monitor
   reservation at 2D00h–2DCBh and the bridge at 3000h. Derive MAPIMAGE, the
   shadow address and all image checksums from the link map. The saved map's
   resident address stays unchanged. Also enforce the OS continuation limit
   at 4130h where raw I/O begins. RC2014 ends at 412Bh exclusive, leaving
   five bytes. The apparent 4300h slot limit overstates usable space.
4. **Separate device I/O from mapping.** Replace the [boot reader](../../src/banked/reader.inc),
   z80pack disk mapper, console, auxiliary devices, time and shutdown bindings.
   Recovery also directly selects disk units, clears track state, polls the
   clock and emits console output. Retain the checked sector-zero restore in
   [recovery-warm](../../src/banked/recovery-warm.mac), with a native restart.
   Stage controller transfers in bank 0 and keep explicit ownership of BIOS
   and BDOS DMA addresses. Bridge caller data through GET/PUT. Never switch
   away during an outstanding physical transfer. Rework the disk geometry,
   boot record positions and installation checks for each medium.
5. **Start with polling.** The tests run with interrupts disabled. For a managed
   interrupt profile, prove safe vector fetch and stack use in every mapping,
   including interrupted page-pair writes, and preserve the caller's interrupt
   policy. Do not issue unconditional EI on return. NMI needs an independent
   solution because DI cannot mask it and 0066h overlaps an FCB. See the
   [stack and interrupt analysis](2.0-BANK-SERVICES.md).

## IMSAI first

The pinned z80pack Z80 configuration has bank 0 plus seven selectable 48 KiB
segments. Port 40h reads and writes the active bank. Select 0, 1 and 2 and keep
C000h–FFFFh fixed. A single OUT has the same size as cpmsim's selector. Use
the [IMSAI bootstrap](../../src/platform/imsai/boot.mac), SIO-2 and FIF as
starting points. The normal ROM at D800h–DFFFh would leave a hole in the TPA.
A direct HEX launch with the fixed ROM failed the fill test. With banked ROM
enabled, the MPU-A boot and F3h overlay release succeeded. Preserve the
settling instructions and check both low vectors and high RAM on recovery.
Do not install the Standard resident image or inherit its TPA ceiling.

The next IMSAI build should load the checked Banked core and recovery monitor
via FIF. The stock 77 × 26 × 128 geometry has 250.25 KiB, but the Banked
distribution's system reservation and native boot layout must be reconciled
before reusing a disk. Run destructive disk tests only on disposable copies.

## RC2014 direct paging and RomWBW

The test uses EmulatorKit's Z80, ACIA and 512 KiB ROM / 512 KiB RAM paging
model. Pin pages 62 and 63 at 8000h and C000h via 7Ah and 7Bh. Map pairs
32/33, 34/35 and 36/37 at 0000h and 4000h via 78h and 79h. Install the
initial map from ROM, then run from fixed RAM before replacing page zero.
Keep paging enabled. These page IDs are a test allocation, never assume them
under firmware. Select a storage board and boot format before building the BIOS.

Two OUTs can expose a mixed mapping. The probe saves AF on the common stack,
maps the two pages, restores AF and records the logical bank in a common byte.
This adds 148 common bytes and one private byte. The shadow records intent.
It cannot detect an application or firmware writing paging registers directly.
Require a single owner, explicitly restore mappings at firmware boundaries,
and re-establish known mappings on restart. Qualify a wrong-map case before
claiming equivalence to hardware readback. An interrupt must never dispatch
on a partially changed mapping or stale shadow.

Treat [RomWBW/HBIOS](../../src/platform/romwbw/README.md) separately. Its
FE00h–FFFFh proxy leaves 225 bytes with the release gate or **77 bytes** with
the tested RC2014 gate. This is a budget comparison only. HBIOS chooses
its own bank IDs, uses FFF0h, and may require different switching code.
Check the actual firmware inventory, stack, proxy, interrupts and restoration
around each call. Split firmware copies at 8000h and stage 512-byte sectors
outside the TPA. The [earlier firmware probe](../../tools/check_banked_hbios.py)
targets Standard on emu_avw. It does not qualify a Banked RC2014.

## Evidence and remaining release gates

Run from the repository root with the extracted 1.0.3 kit, the adjacent
PlatformLab emulators and Udo Munk's z80asm 2.1. The layout test also uses the
normal Banked source build prerequisites. All builds use temporary directories.

```sh
python3 -B tools/check_banked_platform_layout.py "$KIT"
python3 -B tools/check_banked_platform_gates.py ../PlatformLab
../PlatformLab/Check.command
```

Tested on macOS arm64 with z80pack 91fd28eb04e675c2127df88ed3f40675e15282e2
and EmulatorKit b145b9003d94af73f92cca7f73c0ab1c6be6951d. The separate bank
tests detected deliberately aliased banks on both machines. The layout test
uses the 800 KiB distribution inputs and measures substitutions in disposable
builds. It retains cpmsim startup and devices. Those builds are not boot media.

The [gateway probe](../../tools/check_banked_platform_gates.py) loads a small
test program at 0100h and fills and verifies the remaining space through F8FFh.
Both machines passed cold entry, a BIOS vector, CALL 5, nested bank 2 → bank 0
→ bank 2 callback, 128-byte GET/PUT spanning the split, rejection of a write
ending at F900h, stack sentinels and RET through warm entry. The test uses
the actual gateway with synthetic service endpoints. IMSAI reads the probe
from a temporary FIF disk. RC2014 runs a custom diagnostic ROM.

Before release, boot the full system to A0, load and execute an actual
63,488-byte COM from disk, reject a 497th record, exercise both BIOS and
BDOS disk reads and writes on each side of and across the split, and compare
media and canaries. Repeat after Ctrl-C, warm boot, RSX install/removal,
failed recovery and retry. Verify STAT MEM, NDR, configuration persistence,
the compatibility suite and the unchanged cpmsim distribution. Physical
hardware and interrupt-enabled operation require separate evidence.
