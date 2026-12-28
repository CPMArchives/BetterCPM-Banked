# EA-111-01 · GET writes into the system bank

28 December 2026 · Developer remediation · Independent retest requested

## Reproduce the fault

Use a disposable image. Put NOTE.TXT on A0 with the ASCII bytes of “Ordinary document”, CR, LF and 1Ah padding to 128 bytes. Run VER /V, GET NOTE.TXT and VER /V again. Wait for a fresh prompt after each command. The document is data and must never be executed.

On cpmsim with the unmodified parent e18bb190 and CPX head 3c0928b0, the first VER worked, GET reported LOADED and the second VER failed to return. Engineering Assurance also reported the issue on three published Banked 1.3 R2 cpmsim images. No published disk has been changed here.

## Evidence for the cause

The Standard monitor from 446d7d97 reads directly into a numerical DMA address. The Banked builder in 035a7f64 included the shared monitor. In Banked, private CALL 5 belongs to the system bank. Banked launch.mac already reads COM records privately and explicitly copies them to the application.

On the unmodified 63K MMS cpmsim parent, PEEK 100 10F before GET returned the exact 16 bytes at raw disk offset 8080h, the start of the system component loaded at 0100h. After GET the same private read returned the document.

| Sample | Bytes |
| --- | --- |
| Before | AF CD 03 10 DB 15 B7 C2 56 04 21 00 30 11 00 C0 |
| After | 4F 72 64 69 6E 61 72 79 20 64 6F 63 75 6D 65 6E |

This explains the failure without invoking CPX. A resident command can still run before the overwritten system path is needed. A second defect surfaced when a valid two-record GET followed an earlier GET. The parser resets only the drive and name. Clearing the rest of the FCB prevents inheritance of the preceding file position.

## Maintenance correction

Read via private DMA at 0080h. Only a successful read may publish a record through PUT. Use the matching bank gates for PEEK, POKE and SAVE. Reject an excessive SAVE span before deleting the target. Preserve the original GET bounds, command syntax, BCP1 slot and CPX API. The 1E00h exclusive GET ceiling is independent of the maximum COM size.

The two RomWBW layouts share one CCP image. Both resolve the gates through private jump entries at 05FAh and 05FDh, and the window through a pointer at 4EFDh. Install the matching system core and CCP together. A CCP-only swap onto an older core lacks those entries. The build checks for overlaps. The CCP remains 8,694 bytes before its two-byte checksum, with eight bytes free.

## Verification for Engineering Assurance

Build with the 1.0.3 seed and stock RCZ80_std 3.6.0 ROM. Follow the [six-profile commands](2026-12-28-banked-cpx-runtime.md#reproduce) on the corrected integration tree. Use only disposable emulated drives, including a fresh MD0 for RomWBW MMS. The pre-CPX control is the maintenance change applied alone to e18bb190. That control can also be checked manually using the sequence below.

1. Repeat the original three commands. Check the version, TPA and prompt on both sides. Use PEEK 100 10F and Ctrl-C to inspect and leave the pager.
2. Load a two-record sequence of bytes 00h through FFh at 0180h. Launch a single-record COM at 0100h to verify all 256 bytes in application memory. This prevents a private-bank PEEK and a private-bank GET from accidentally validating one another.
3. Load one record at 1D80h. Reject a one-byte overrun at 1D81h, page-zero overlap at 00FFh, wrap at FFF0h and a start of 6000h. Verify the earlier bytes remain intact. Check a missing file and an advertised record with an absent data block. After READ ERROR require a working VER /V.
4. Load the sequence at 0100h, POKE two bytes, SAVE one page, attempt SAVE 255 to the same name and verify the saved data is still intact by reloading it elsewhere. Repeat GET and execute the maximum COM, 64,512 bytes for 63K or 63,488 bytes for 62K.
5. With CPX, verify shutdown on GET, membership, reconstructed extension dispatch and the full CPX regression suite. Monitor commands can retire the cached package chain.

The repaired parent passed the focused monitor sequence in all six emulator configurations. On the integrated cpmsim disks, additional export comparisons matched all 128 default bytes and all 7,424 bytes of a 58-record file. The checks rejected 59 and 513 records. Both association profiles and the extended 63K nested shell suite passed. The active MMS slots are byte-identical to the original CPX review images, including the six padding bytes after the 506-byte RomWBW kernel. The cpmsim kernel uses 512 bytes.

A separate legacy build using build_banked_commands.py directly with the 1.0.3 seed exceeded the system slot by four bytes on both the untouched parent and this change. The supported build_banked_13.py path completed. The [subsequent standalone repair](2.0-REFERENCE-BUILD.md#current-regression-check) restored both shell builds and qualified replacement. Hardware, GO and JUMP, replacement CCPs and publication of a maintenance release remain outside this verification.
