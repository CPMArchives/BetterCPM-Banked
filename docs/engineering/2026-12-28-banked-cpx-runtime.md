# Restoring dynamic command packages on Banked

Engineering results from 28 December 2026, based on Banked e18bb190. Independent assessment is pending.

## What changed

[The historical comparison](https://github.com/CPMArchives/BetterCPM-Banked/pull/108) found Standard's working ordered profile and Banked's incomplete port. [The placement study](https://github.com/CPMArchives/BetterCPM-Banked/pull/85) tested reconstruction. This implementation uses the Standard Function 176 handler, CPX.COM parser, BCPX2 stream loader, lifecycle and dispatch routines, and the existing A through P adaptation of the RCP sources. The build extracts these sections in a disposable tree. Classic floppy builds keep their previous client.

The normal BCP1 command image keeps its 8,704-byte replacement slot and CRC. PROMPT remains built in. A cold boot names RCP in the first slot. The CCP assembles the chain on demand after core lookup. A successful chain is reused until shutdown, a monitor operation or a warm return. Shutdown is in reverse order. The monitor hook retires the chain before POKE or GET could change a callback. The package area is scratch and a full transient can overwrite every byte. No extra bank or MMS allocation is required.

## Compatibility

Public CALL 5 with C=176 and DE pointing at the 12-byte version-1 request uses Standard's ordered four-name profile. Operations 0, 1 and 2 enumerate, load and unload. Enumeration returns 1 with a padded name or zero at the end. Changes return zero on success and FFh on rejection. Duplicate load and absent unload succeed without reordering. Nested shells share this profile.

As in Standard, the list denotes requested membership. The raw service only operates on names. CPX.COM additionally checks for a supported service and preflights new loads against the available space, checked carrier and binding. Files stay on A0. A missing or damaged carrier on a later reconstruction emits CPX? and is skipped. A failed initializer rolls back the completed prefix. The user can still run CPX UNLOAD to remove the offending name. An initializer failure does not remove an entry from the profile. Arbitrary package-local state is not promised across reconstruction.

Public BCPX2 modules use the zero public binding. The private RCP uses the Banked binding BCPB-CPX-ABI-1.0. Standard's private RCP must be rebuilt because its internal BIOS and version-directory addresses differ. CLS calls the Banked monitor, VER options reach VER.COM, and resident ERA retains a positive confirmation before deleting the displayed selection. Use :DIR or .DIR and the equivalent prefixes on other commands for the enhanced transients. The resident ERA confirmation applies to the entire selection. Use :ERA /C for individual review.

## Placement

| Item | Location or size |
| --- | --- |
| Protected dispatch | 40EBh on linear 63K, 4200h on the other layouts |
| Profile, validity and service | 4F00h through 4FFFh and request entry at 4BF4h |
| Monitor hook | 16F5h through 16FDh |
| Public line buffer during transient input | 1CFFh through 1DFFh |
| Checked reconstruction overlay | Core disk offset 9E00h, 2,048 bytes |
| cpmsim command scratch | 9000h through EFFFh |
| RomWBW command scratch | 8000h through BFFFh |
| Header and record workspace | 1,536 and 128 bytes |
| Page-aligned package capacity | 20,736 bytes on cpmsim and 12,544 bytes on RomWBW |
| RCP | 7,993 executable bytes, 731 relocations, 8,192 allocated bytes |

The study's 4F00h page overlaps the original 257-byte BDOS line buffer. The public line service now borrows retired editor scratch. The Function 176 route precedes the MMS patch at 13E8h and avoids both warm stubs. An early integration build returned false success after MMS activation. The final tests enumerate the actual names and invoke commands after activation.

## Verification

The full build used the 1.0.3 seed and the stock RCZ80_std 3.6.0 ROM. Only disposable emulator disks were changed. RomWBW MMS activation was exercised with a fresh emulated MD0 explicitly assigned and detached. Plain configurations require no RAM disk reclamation. The resident kernels were compared byte for byte with the assembled inputs including slot padding.

| Emulator | TPA | MMS | Verification |
| --- | ---: | --- | --- |
| cpmsim | 64,512 | active, 512 bytes | Pass |
| cpmsim | 64,512 | absent | Pass |
| cpmsim | 63,488 | fallback | Pass |
| RomWBW | 64,512 | active, 506 bytes | Pass |
| RomWBW | 64,512 | absent | Pass |
| RomWBW | 63,488 | manual fallback | Pass |

Tests ran the maximum COM with two and three extensions, verified dispatch afterward, and repeated with RCP alone. They also exercised four simultaneous names, duplicate load at capacity, refusal of a fifth, middle removal, cache reuse, reverse shutdown, failed initialization and rollback, a 240-character BDOS line, POKE, oversize COM rejection, NDR, bad CRC and missing files. The hidden-transient cases removed DIR, ERA, REN and TYPE. Test packages are generated only on disposable disks. Additional invalid-binding, relocation and allocation cases are in the same harness.

The identical four binary probes from the Standard 1.4.1 comparison returned the same six result/request byte strings and two DIR identities on both 63K targets. The sequence enumerated RCP, rejected version 2, unloaded RCP, enumerated the empty profile, ran the transient DIR, restored RCP, enumerated again and ran its resident DIR.

On cpmsim the extended 63K shell suite covered SUBMIT, XSUB, interruption, three levels, provider ownership and stale tokens. The focused ECP fixture replaced ECP.COM on a disposable copy. Separate association tests used the shipped resolver on 62K and 63K. Shell-helper corruption and missing MMS initialization recovery also passed. These checks do not establish physical hardware behavior, arbitrary third-party CCP compatibility or full release qualification.

## Reproduce

Use the repository's normal build tools and the emulator paths below. The RomWBW argument is a raw boot image. The suite makes a disposable first-slice copy before inserting test packages.

```sh
python3 -B tools/build_banked_13.py "$KIT" "$OUT" "$ROM"
for profile in enabled plain; do
    python3 -B tools/check_banked_cpx.py "$OUT/$profile/disks/drivea.dsk" "$SIM"
done
python3 -B tools/check_banked_cpx.py "$OUT/enabled/62/disks/drivea.dsk" "$SIM" --tpa 62 --hide
python3 -B tools/check_banked_cpx.py "$OUT/enabled/Banked-Boot.img" "$RC" --rom "$ROM" --dual --mms
python3 -B tools/check_banked_cpx.py "$OUT/plain/Banked-Boot.img" "$RC" --rom "$ROM" --dual --hide
python3 -B tools/check_banked_cpx.py "$OUT/enabled/Banked-Boot.img" "$RC" --rom "$ROM" --dual --tpa 62 --hide
```
