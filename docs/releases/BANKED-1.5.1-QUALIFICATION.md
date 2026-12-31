# Banked 1.5.1 release qualification

Qualification is in progress. PR #150 remains a draft; merger and publication
are withheld. The strict decision release gate is blocked by the outstanding
central-intake candidate. This report does not authorize a release.

## Candidate and assurance

The six unpublished archives pin clean source
`15025239a52890595104f8063cd0a9e5e1f5dda0`, based on released `banked-v1.5`.
The later evidence-only change does not alter guest code or package contents.
Archive hashes and provenance are in
[evidence/banked-1.5.1](evidence/banked-1.5.1/README.md).
The historical 1.5 packaging recipe is unchanged. The separate 1.6 programme is
excluded.

Fresh independent-agent review is complete for corrected-code layout, retained
callers, reader compatibility, source reproducibility and package integrity.
Its [revision-bound report](evidence/banked-1.5.1/independent/report.md) records
no unresolved finding within that scope. Its fresh eight-profile build reproduced
all 20 image hashes, and its independent assembly reproduced all six ZIPs
byte-for-byte. Runtime tests below belong to the coordinator; the reviewer did
not observe them. No human or organizational assurance sign-off is claimed.

The first review identified the retained SHLL PENDING binding to the old 248Dh
continuation, inside the new input buffer. The corrected stage binds it to 255Dh;
source and installed-overlay checks enforce that binding. Initial passing tests
at fa9411c0 are superseded and are not evidence that this corrected release is
qualified. The first review session ended without a completed assessment.

## Memory ownership and compatibility

The live association overlay owns 1C00h–1DFFh through application file handling
and return cleanup. Public Function 10 input exclusively owns 245Ch–255Ch,
including its maximum/count fields and 255-character storage. It ends before
retained continuation 255Dh–255Fh and initialization jump 2560h–2562h. Editor,
Bank 2 completion, shell queue, session initialization and private-worker fixup
bindings follow those relocated entries. No retained caller may target the
reclaimed input bytes. Neighboring history/state is retained, never lent to
input. Existing input remains non-reentrant.

The installer owns 3C3Fh–3C73h, 2636h–2675h and 2A8Ah–2AAEh. Its control-flow
pieces never execute in the buffer or either reader record. Active reader
298Ah–2A09h and documented staging 2A0Ah–2A89h remain intact. The format, entry
origin, shared command services and publication behavior remain compatible.
Diagnostics touch only free tails 2676h–2687h, 2AAFh–2AB2h and 3C74h–3C80h:
35 bytes total, largest span 18. The retained descriptor begins at 3C81h.

All 20 images independently reassemble to the installed CCP and both matching
8192-byte B2 SYS/BAK copies, with valid checksums. Resident common/MMS bytes match
released 1.5 exactly. MMS remains within 512 bytes (506 on RomWBW, 512 on cpmsim).
The existing bank count, 62/63K TPA and seven optional RSX admissions remain.
Stock RCZ80_std 3.6.0 ROM hash is
`d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb`.

## Qualification method

Build all eight profiles with `tools/ccp15/build.sh`, then run
`tools/association151/layout.py` against the released comparison media. The
committed `packaging/banked-1.5.1/qualified-images.json` pins all 20 results.
The new packaging recipe requires a clean matching HEAD, verifies all six
published 1.5 template ZIPs, the corrected image catalog and stock firmware,
and exposes the completed output by directory rename. The independent review
checks internal/external manifests, exact retained template files, source labels,
provider correspondence and all fifteen non-system standalone slices.

Ordinary corrected-image input, queue, shell and retained regressions use the
recipes in `tools/association151`. Package recipes and input directory layout
are retained in `tools/association151/packages/README.md`. All media writes go
to disposable image copies. Browser HTTP requests are blocked. No tag, asset
upload, release publication or physical-device operation forms part of these
recipes.

## Completed package checks

All four offline browser-installer combinations passed using matching headless
Chromium through Playwright 1.60.0: ordinary/MMS × HD512/HD1K. For each, actual
HTML file input and download first insert at slice 6, then skip occupied slice 6
and preserve occupied slice 8 while inserting into blank slice 7. Output length,
reserved prefix, every existing Combo slice and bytes after the insertion are
checked against the source; inserted bytes match the matching native slice.

The unpacked cpmsim kit compiles its shipped runtime from source and boots MMS,
ordinary 63K and 62K factories. VER and VER /V report 1.5.1. Restarts retain the
working disk and leave factories unchanged. A fresh kit defaults to MMS; an
existing ordinary 63K state retains that default. Normal `--create`/`--write`
operations pass and the session lock refuses a concurrent second launch.
Packaged MENU, FILES, shell-service and MINI sources assemble; the service packs.
The assembled custom reader installs as CHECK.CCP, transforms SHOW, and returns
to DEFAULT successfully using the preserved interface.

All 24 ordinary SHLL-after-input cases passed: eight profiles × counts 0, 8 and
255. Each verifies input count/content, an unchanged application sentinel,
SHRUN ECHO execution, the original A4 context and the next 1.5.1 VER response.
The installed-overlay binding is checked before boot.

All four standalone cases passed: ordinary/MMS × automatic 63K/manual 62K.
They report 1.5.1, run the matching maximum-size application and inspect HD512
configuration. All fifteen non-system slices remain byte-identical after boot.

All four native-slice runtime cases passed: ordinary/MMS × HD512/HD1K, using
the actual browser-produced Combo insertion. Each boots both memory modes,
checks CONFIG replay, copies VER through PIP, compares copied bytes, checks the
filesystem and proves every byte outside the destination slice unchanged.
HD1K reserved extents remain unchanged. Only expected configuration kernel
sectors change. These are byte-preservation and Banked boot checks; they do not
claim functional boot testing of the six original Combo operating systems.

Further native-install/input/regression results will be recorded when complete.

## Remaining release gates and limits

The [central-intake handoff](evidence/banked-1.5.1/central-intake.md) is prepared.
`tools/decisions.py check` passes against 1172 family records; register tests pass
with one skip. `tools/decisions.py release` explicitly fails with “Outstanding
candidate records require release review.” The designated central editor must
reconcile/admit the candidate before the Banked pending record can be removed
and the strict release check rerun. No local ID or assessment waiver is used.

No physical-hardware, interrupt-latency, sustained timer, lossless unpaced input
or filesystem-durability claim is made. Existing 1.5 UART/timer/MMS limits remain.
Persistent disk damage was not established by the incident evidence. Accepted
platform limits are retained, not expanded by passing emulator tests. Explicit
owner approval is still required for merger and release publication.
