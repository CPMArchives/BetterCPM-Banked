# cpmsim 1.3 association help regression

The original 1.3 cpmsim ZIP reproduced `HELP: Damaged or unreadable help data.`
on all three profiles. The association member was present but lacked the
Markdown heading used by the reader. The other topics had headings.
The build now verifies the embedded topic and its heading.

On macOS, the original kit files were checked against their internal SHA256SUMS.
For each factory disk, unpacking HELP.LBR and rebuilding with help_library
reproduced the library byte for byte before the edit. Adding the title and
paragraph breaks retained the five-record member and the library size.
Only the member, its directory checksum and padding field, and the directory
CRC changed on each disk. The refresh reused the verified simulator sources,
the updated launcher and guide, and the three corrected factory disks.
All 75 entries in the new internal manifest verified after extraction.

Run the test from a disposable fresh extraction, setting TEST to the absolute
path of [the Expect script](../../../../tools/test_cpmsim_assoc_help.exp).

```sh
expect "$TEST"
expect "$TEST" 62
expect "$TEST" 63
expect "$TEST" mms
```

| Invocation | Selected | ASSOC → STAT → ASSOC | Quit and EXIT |
| --- | --- | --- | --- |
| No arguments | 63K MMS | Pass | Pass |
| 62 | 62K | Pass | Pass |
| 63 | Ordinary 63K | Pass | Pass |
| mms | 63K MMS | Pass | Pass |

Each ASSOC check required the title, text and script configuration examples,
the last sentence and the reader prompt. Q returned to the CCP. The default
profile also passed BIG through FCFFh and reported MMS active.
These results cover fresh cpmsim factory disks. Existing working disks,
browser media and RomWBW downloads were not replaced.
