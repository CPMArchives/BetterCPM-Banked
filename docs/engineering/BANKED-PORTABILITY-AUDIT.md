# BetterCP/M Banked portability audit

28 December 2026 · Banked e18bb190 plus IMSAI diagnostics · implementer evidence

**The fixed MMS allocator can run on the IMSAI within its existing slot.**
The [probe](../../src/banked/imsai/allocator-probe.mac) used the cpmsim
source with two assembly constants changed. A complete IMSAI operating system
still needs a bootstrap, gateway, devices, pool binding and recovery.
The major portability problem is describing what remains accessible during
each mapping change. One split address cannot express all three machines.

## What ran

| Check | cpmsim linear | RomWBW RCZ80_std 3.6.0 | IMSAI Z80 |
|---|---|---|---|
| Fixed component at 5600h | 512 bytes, matched disk | 506 bytes, matched padded disk slot | 512 bytes, executed in isolation |
| 0100h–FCFFh, 504 records | BIG passed, next record rejected | BIG passed, next record rejected | Diagnostic data verified through FCFFh |
| 0100h–F8FFh, 496 records | Separate image, BIG, oversized refusal, BIG again | Manual selector, MAX62 and oversized refusal | Diagnostic data verified through F8FFh |
| MMS at 63 KiB | Active, 122,240 bytes free | Explicit disposable MD0 claim, 244,992 bytes free | No pool installed |
| Recovery and coexistence | Two RSX cycles, NDR save/load and SPAN | Same, plus 63→62→63 saved configuration, assigned MD0 refused | Repeated fresh boots only |

The 62 KiB fallback retains the ordinary core. The current MMS profile guard
requires FD00h. No claim of active 62 KiB MMS is made. The two TPA budgets
leave 768 and 1,792 bytes respectively above the program. The fixed MMS
component occupies a separate 512-byte system-bank slot, including its local
scratch. Neither figure includes all MMS code. Banked services, borrowed
gateway workspace, bootstrap and installer require their own lifetime checks.
The [linker](../../tools/banked_mms.py) checks 1,320/1,385-byte tails and
106/94-byte overlays for cpmsim/RomWBW respectively. Overlays reuse space.

## Where the targets differ

| Question | cpmsim | RomWBW | IMSAI |
|---|---|---|---|
| What is installed? | Enabled 63K image requests 16 × 36 KiB plus shared 28 KiB, 604 KiB configured | 512 KiB RAM reported as 16 × 32 KiB, only three HBIOS application banks in this profile | Eight 48 KiB private regions plus 16 KiB shared, 400 KiB |
| Which addresses stay visible? | 9000h up at 63K, 8000h up at 62K | 8000h–BFFFh shared at 63K, upper 16 KiB changes by role. Ordinary 62K uses HBIOS lower-bank switching | C000h up after ROM release |
| How does a switch work? | Decimal ports 20/21/22 configure count, select/read bank and configure split | Firmware logical selection plus temporary physical 16 KiB pages on qualified hardware | Read/write selector 40h. Release overlay via F3h with settling instructions |
| Who owns extended memory? | Banks 4–11 serve RAM256. MMS uses 32 KiB each in 12–15 | MD0 remains firmware-owned until verified claim. Exclude first 8 KiB, manage 248 KiB | Unknown until reservations are established. Bank 7 is scratch in one test only |
| How does a disk record move? | Host block service via decimal port 163 | Firmware unit, bank, slice bounds and 512-byte sector translation | FIF descriptor at port FDh with one 128-byte sector per CP/M record |
| Where does console I/O go? | Status/data ports 0/1 | HBIOS character calls | SIO data/status 02h/03h. Diagnostic tested output only |
| What selects the fallback? | Separate image | Boot selector checks the firmware or takes manual 6 | Undecided. Diagnostic uses separate generated disks |

The [RomWBW layout](../../profiles/tpa63/rc2014/layout.patch) maps 16 KiB
pages by role. System uses 0,1,6,7 and application uses 2,3,6,5. Services
uses 4,7,6,7. These are relative page indices. The repeated page 7 is an
alias. The high application gateway and the firmware proxy occupy different
physical pages. Reading the firmware's logical bank alone cannot reconstruct
temporary mappings. The generic 62K report also omits the firmware exclusion,
so its shared tail should never be treated as allocatable.

On cpmsim the [linear profile](../../profiles/tpa63/linear/layout.patch)
changes the split at build time. Its RAM disk and MMS deliberately use
smaller windows than the private region. Copying its bank numbers to IMSAI
would refer to absent RAM. Copying its 256 KiB disk reservation would also
exceed the 192 KiB left if four whole 48 KiB banks were dedicated to system,
application, services and loader. This is a sizing example, not an adopted map.

## Reuse and design choices

Keep CP/M vectors, BDOS semantics, CCP, NDR, RSX, public MMS operations,
128-byte accounting and grant policy common. Preserve existing platform
exits and borrowed workspace until replacements pass the same checks
(EDR-1007, EDR-1021, EDR-1073). The following are proposed source-level
contracts. They imply no extra runtime dispatcher or public ABI.

| Boundary | Shared requirement | Platform evidence required |
|---|---|---|
| Boot and ownership | Describe usable ranges by role and phase, count physical storage once | Reserve firmware, vectors, stacks, devices and recovery. Validate before claiming memory. Fail closed on an unknown mapping |
| Enter and return | Preserve caller mapping, stack, registers and interrupt state across nesting and errors | Identify code and stack that remain accessible at every transition. Use readback, firmware, or a maintained shadow as appropriate |
| Move and map | Translate a logical range into physical runs. Validate bounds before the first write | Split at page, alias, owner and device boundaries. Prove overlap handling and restoration. Stage when DMA cannot reach the owner |
| Devices | Retain CP/M record and character semantics | Bind readiness, input/output, geometry, media change, error returns and DMA ownership independently of the allocator |
| Lifecycle | Distinguish cold acquisition, warm cleanup and interrupted recovery | Prove retry or safe refusal, including missing startup files, occupied media and stale state |
| Reporting | Keep total, managed and free distinct | Derive totals from the same physical ranges used by the loader, account for pinned bytes and aliases |

**Recommended first experiment.** Describe the existing maps as build
inputs and regenerate the existing constants without changing the emitted
cpmsim or RomWBW binaries. Verify byte identity for unchanged paths. Keep
native switching sequences inline. A runtime table would need a measured
benefit at zero spare fixed bytes on cpmsim. A separate IMSAI fork would
duplicate allocation and error policy. Build-time specialization costs
separate images and requires testing each layout, but can preserve the
present instruction counts. Retain explicit platform code for firmware
ownership and nonuniform paging.

The current [staging step](../../tools/build_banked_tpa.py) copies sources,
applies target patches and then edits the resulting assembly. Audit the
effective build, including [MMS staging](../../tools/banked_mms.py), before
moving each constant. In particular, the fixed kernels differ in the copy
window, scratch, transfer clipping and record handling. The
[linear pool](../../src/banked/mms/resident.mac) and
[RC pool](../../src/banked/mms/rc/resident.mac) have different PAGESEL
arithmetic. Preserving the fixed kernel alone does not adapt either pool.
The platform signature check, STAT, install commands and recovery also need
consistent bindings. Avoid introducing IMSAI-specific branches in BDOS.

## IMSAI evidence and next acceptance tests

The [allocator test](../../tools/check_banked_portability.py) changes PORTM
from decimal 21 to 64 and META from 15 to 7 in a temporary assembly.
It boots via the Standard MPU-A sector and copies the fixed binary to 5600h.
It allocates three and two units to different owners, compares both seven-byte
records, rejects a wrong-owner free, compacts the table, resolves the last
valid ordinal, rejects the next, frees the remaining allocation and checks
empty count, bank 0 and a bank 0 sentinel. The test uses the kernel's private
copy window and runs with interrupts disabled. It does not transfer user
payloads or test the BDOS gateway. The first IMSAI probe separately verified
all eight banks, a BFC0h split transfer, exact disk changes and a BFFFh
corruption control at both sizes. Neither probe ran concurrently with the OS.

Before choosing a production map, load a checked core through FIF, exercise
failed load and retry, then prove nested application → system → service
returns with stack canaries and both ROM states handled. Check BIOS and BDOS
DMA below, across and above C000h with a different system bank selected.
Boot to A0, run 504/505 and 496/497 record pairs through the CCP, and repeat
after warm entry. Verify public MMS calls, abandoned mappings, busy devices,
interrupt restoration, NDR, RSX and saved CONFIG before claiming parity.
Physical hardware, arbitrary firmware and independent assessment remain open.

## Reproduction

Use z80asm 2.1, cpmtools, the pinned simulators and disposable working
directories. The local final kit was incomplete. This run extracted the
1.0.3 RC2 kit into scratch and replaced only its disks/800/drivea.dsk with
the repository's website/live/drivea-1.0.3.dsk matching the builder's required
SHA-256. No digest check was disabled. This is engineering evidence for these
inputs, not release reproduction. ROM and simulator paths are external.

```sh
python3 tools/build_banked_linear.py "$KIT" base/disks/drivea.dsk
python3 tools/build_banked_tpa.py "$KIT" full --linear --rom "$ROM" --mms
python3 tools/check_banked_portability.py full "$IMSAI" --fallback base/disks/drivea.dsk "$CPM"
python3 tools/check_imsai_banked.py "$IMSAI"
python3 tools/test_mms_integration.py cp "$CPM" full/disks/drivea.dsk extensions
python3 tools/test_mms_integration.py rc "$RC" full/Banked-USB.ide "$ROM" mmsextensions
python3 tools/check_mms_layouts.py "$RC" "$ROM" full/Banked-USB.ide
```

| Input or result | SHA-256 |
|---|---|
| Seed drive | 6d2893fb50831e3beb3d12e573b40da835336c119cfd0e51f681af48bb086300 |
| cpmsim 62K | d24f2a966d99a25c9334b2db0de584d2903cc828fb8770949da47560636ccf18 |
| cpmsim 63K MMS | 04f2cb2da5d52ba8c3aee6ba19711581e0bd75029a945168fda89188a7ed7d86 |
| RomWBW dual | f4fa5c8e8965d4e46a758045c6a24769d38767123069551d75a2aa6f2bb399a4 |
