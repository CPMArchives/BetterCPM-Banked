# Banked 1.5 incident — buffered input corrupts active file associations

**Confirmed on released cpmsim and RomWBW media.** A program launched through a file association can read a line, successfully open and close a file, then lose the command prompt on return. Treat this as a high-priority maintenance defect. Until corrected, invoke interactive handlers directly, supplying the filename explicitly where supported. No safe input length is established. The investigation did not establish persistent disk damage.

## Release evidence

Downloaded the [1.5 release](https://github.com/CPMArchives/BetterCPM-Banked/releases/tag/banked-v1.5) cpmsim, Standalone and Standalone-MMS ZIPs and verified all three against published SHA256SUMS. Tested disposable copies of the factory disks, first standalone boot slices and selected complete driver images. Only fixture files and supported configuration commands were added. No operating system code was modified. The standalone tests use the first 8,519,680 bytes. Slices distribution ZIPs, upgrades and physical hardware were outside this test.

| Published media | cpmsim | RomWBW |
|---|---|---|
| 63K MMS | factory/mms | Standalone-MMS boot slice |
| 63K plain | factory/63 | Standalone boot slice |
| 62K | factory/62 | 62-basic complete |
| 63K TCAP | 63-tcap complete | 63-tcap complete |

With eight lowercase x characters, **all eight direct launches returned to A4 and executed VER. All eight C associations lost the prompt** after COUNT=08 FILE OK. The uninstrumented cpmsim built from the release runtime reported interrupts disabled and HALT. The ordinary RC2014 emulator printed the same !] diagnostic and no prompt within nine seconds. An explicit jump to zero in place of RET also failed on both factory MMS profiles. The controls printed BetterCP/M Banked 1.4.1 from VER despite the verified 1.5 packages. The [tagged media builder](https://github.com/CPMArchives/BetterCPM-Banked/blob/banked-v1.5/tools/banked_release_media.py) contains that older text. Check version identification separately when packaging a correction.

## How it fails

1. From A0, configure a C association for TXT with the fixture handler. Switch to A4 and select A7:NOTE.TXT. The [launch stub](../../src/banked/astub.mac) loads the [association overlay](../../src/banked/assoc.mac) at 1C00h–1DFFh and records the original location. Its entry routine returns, but file redirection and cleanup still need the overlay.
2. [Build staging](../../tools/banked_cpx.py) replaces the original [console](../../src/banked/console.mac) buffer address with 1CFFh. Public BDOS Function 10 writes the maximum, count and text starting there. A 255-character request occupies the entire upper 257 bytes of the overlay.
3. At entry to 4C18h both observers saw ACTIVE=1. At file service and again at 4903h the input had replaced part of the routine. At 1D05h both observed ACTIVE=2 and the CPU entering the overwritten restore code. The original drive and user bytes were still intact in this short case. No guess about a timeout is needed to establish corruption.
4. The B case also lost the prompt. The S fixture used a SUB association with a test handler, without submitting a real queue. It returned to A4 despite entering damaged code on both machines. A two-character C case returned on cpmsim. At 255 characters the saved location, queue state and file hook were overwritten on both machines. cpmsim regained a prompt, while RomWBW reported BAD INT and !]. This variability makes a prompt-only test inadequate.

The [32 observations](evidence/banked15-association/runs.jsonl) include the eight matched pairs, explicit warm exits and instrumented follow-ups. Observer rows record PC, active flag, 16 bytes from 1CFFh, three from 1D20h and three from 1D51h in hexadecimal. Error fields record an unmet harness expectation. The incident check also requires the diagnostic, successful file operation and absence of the prompt for each eight-character B/C failure. It checks the actual overwritten bytes independently.

## Correction estimate

Keep the 1.5 application contract. The old 4EFFh buffer now intersects CPX control and profile data. Reloading the association on return would be too late for file calls. Moving the line buffer into owned private space is the preferred experiment.

| Candidate Bank 0 layout | Bytes | Action |
|---|---:|---|
| 245Ch–255Ch | 257 | Public line buffer. Borrow the first 128 only while installing a reader between commands |
| 255Dh–2562h | 6 | Relocate both editor jumps and retarget all callers |
| 2563h–2565h | 3 | Remainder |
| 298Ah–2A09h | 128 | Keep the active reader at its published origin |
| 2A0Ah–2AA0h | 151 | Reassemble installer in the former staging area |
| 2AA1h–2AB2h | 18 | Remainder |

The [fit check](../../tools/audit16/assoc/fit.py) reproduced the existing installer and both jump instructions on 13 image inputs and reassembled the moved installer at 151 bytes. This is a capacity result only. The plan requires no extra bank or TPA reservation on paper. It consumes a 49-byte B2STAT test span. Remove that span from the diagnostic before using it. Update the staging rule, private link declarations, editor returns in both banks, selector branch, installer addresses, checksums and build collision assertions together. Verify that no supported replacement layout owns those addresses and that reader installation cannot overlap application or nested line input. Abandon this placement if either assumption fails. Keep reader retirement separate.

Qualify short, empty, repeated and full lines, editing, cancellation, file operations after input, RET, JP 0, interrupted restoration and actual SUB queue commit and rollback. Check drive and user independently, including cross-drive cases. Assert that protected overlay bytes remain unchanged except for authorized state transitions. Exercise CPX persistence, reader replacement and refusal, nested shells, ECP, TCAP, MMS transfers and recovery. Retain seven RSX admissions, maximum COM and oversize refusal, 63K and 62K profiles, the 512-byte MMS ceiling, storage ownership and existing firmware. Rebuild from the release baseline independently of experimental branches.

[Reproduction](../../tools/audit16/assoc/README.md) · [Decision candidate](decisions/pending/2026-12-31-banked15-association-line.md)

No production correction, merge or publication is included.
