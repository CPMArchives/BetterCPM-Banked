# Banked 1.5.1 release qualification

Technical qualification is complete and the aggregate evidence gate passed.
The strict family decision check passed after Banked #152 merged.
Merge and release publication each require explicit owner approval.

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
The reviewer also checked the qualification harness and its evidence gates.
Reported case-identity, archive-binding, status and path/stale-output gaps were
corrected before any combined PASS verdict is issued. The [resolution addendum](evidence/banked-1.5.1/independent/evidence-gate-resolution.md)
records no unresolved static concern. Runtime observations remain separate.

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

## Completed qualification

| Campaign | Completed result |
| --- | --- |
| Independent build/package reproduction | 20 images and 6 ZIPs, byte-identical |
| Corrected input/queue | 81 cases; 230 overlay and 230 retained-jump snapshots |
| SHLL after input | 24 cases across eight profiles |
| Retained regression | 38 invocations |
| Native installation/1.5 upgrade | 24 combinations |
| Standalone selector | 4 cases, both memory modes/editions |
| Native slice runtime | 4 combinations, both memory modes |
| Offline HTML installer | 4 combinations, 8 placements |
| Packaged launcher/SDK | Fresh build, profiles, persistence, reader and samples |
| Aggregate evidence gate | PASS |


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

All 24 native installer combinations passed: ordinary/MMS × HD512/HD1K ×
stock/62K/63K host × fresh/upgrade. Every upgrade uses the published matching
1.5 slice as prior media. Checks cover target boot bytes and the complete logical
file map, including protected startup/configuration data and a user 9 personal
file, then reboot the installed destination and run the matching maximum-size
application. Every byte outside the destination slice remains unchanged. Stock
hosts also exercise refusal of protected/occupied destinations and a blank
upgrade. File preservation is logical content preservation; it is not a claim
that all directory/free-allocation bytes retain their old layout.

The retained regression campaign began serially, then resumed incomplete
independent fixtures concurrently on private copies. Completed matching-image
logs are retained; the interrupted case is rerun. A separate static review
confirmed isolation. Final evidence validation checks each log's embedded source
or provider image digest against the corrected catalog.

All 38 retained release-fixture invocations passed on corrected media. They
cover reader installation/refusal and DEFAULT restoration, CPX state/lifecycle
rollback and interrupted callbacks, both stacks, nested shells/ECP, TCAP, MMS
and driver coexistence, all seven optional services, maximum COM and oversize
refusal, B2 SYS/BAK recovery and B2STAT free-tail diagnostics. The final gate
verified every completed log's embedded source/provider image digest against
the corrected catalog.

All 81 corrected input/queue cases passed: 73 input cases plus eight queue
cases across both platforms. They cover native direct/associated pairs in
62K, ordinary 63K, MMS 63K and TCAP 63K, empty/short/full lines, active ANSI,
editing, repetition, RET/JP 0, cancellation, cross-drive A4 restoration and
queue commit/abort recovery. The checker verified 230 complete 512-byte
association-overlay snapshots and 230 six-byte retained-jump snapshots. Saved
drive/user bytes remain intact; only the documented synthetic S queue-state
transition is allowed. Prompt success is therefore supplemented by exact
protected-memory and environment checks. The renewed observers include the
adjacent jumps in every snapshot; the superseded campaign's 92-jump-snapshot
count is not reused.

The [aggregate result](evidence/banked-1.5.1/runtime/qualification-summary.json)
is PASS. It requires exact unique case sets, explicit passing statuses, every
input/queue/regression image digest bound to the corrected catalog, all reviewed
product source hashes, all six independently reproduced archive hashes and
provenance, and an exact byte/file-set comparison of the unpacked kits. The
[log index](evidence/banked-1.5.1/runtime/log-index.json) identifies 134 retained
logs; the deterministic archive contains copies with local paths removed, with
original and retained hashes recorded. The collector scanned retained bytes
and published a fresh evidence directory only after all checks passed.

## Remaining release gates and limits

The [original intake handoff](evidence/banked-1.5.1/central-intake.md) predates
central registration. [EDR-1173](https://github.com/CPMArchives/BetterCPM/blob/6b60eade875f89dffb5ecf6c007b83779a113dd0/docs/engineering/decisions/accepted/EDR-1173.md)
now records the maintenance decision. This branch removes its pending copy.
[Banked #152](https://github.com/CPMArchives/BetterCPM-Banked/commit/8774b5b6c9e19684b794fd956dc38541f3e064cb)
removed both website candidates after registration as EDR-1174 and EDR-1175.
Running `python3 tools/decisions.py release` on
[Standard main](https://github.com/CPMArchives/BetterCPM/commit/b0b695a019a37f24c9348884a78179f86a674584)
validated 1,175 records and found zero pending candidates on Standard main,
Standard 1.x and Banked main. The maintenance branch release check passed too.
The package evidence checker reproduced the retained summary byte-for-byte.

No physical-hardware, interrupt-latency, sustained timer, lossless unpaced input
or filesystem-durability claim is made. Existing 1.5 UART/timer/MMS limits remain.
Persistent disk damage was not established by the incident evidence. Accepted
platform limits are retained, not expanded by passing emulator tests. Explicit
owner approval is still required for merger and release publication.
