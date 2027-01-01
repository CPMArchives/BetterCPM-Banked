# Banked 1.5.1: isolate buffered input from live associations

This maintenance correction starts at released `banked-v1.5` (`6398a999`). It
contains no 1.6 redesign or command-reader retirement. Merge, publication and
release approval remain withheld. The initial developer campaign below was superseded by a later independent
review finding. This report does not establish release readiness or claim
independent assurance. Current corrected qualification and bounded independent
review are recorded in the [release qualification report](../releases/BANKED-1.5.1-QUALIFICATION.md).

## Verified defect and status

PR #148 remains an open draft with no product correction. Its immutable head
is `bff40297f89ee28d9659e0cd3173d3768cea5efd`, stacked on the separate observer
study. The maintenance branch starts from the release tag, preserving unrelated
workspace work. All three locally retained release ZIPs match published
SHA256SUMS. Fresh extraction reproduces all 13 investigation image inputs.
The investigation's 32 rows validate against the disk hashes, and fresh ordinary
emulator runs reproduce associated failure and direct success on the MMS factory
profiles on both cpmsim and RomWBW.

The staging rule put the public Function 10 buffer at 1CFFh–1DFFh inside the
association overlay at 1C00h–1DFFh. Association entry returning is not the end of
that overlay's lifetime. File calls still execute its PIN routine; cleanup still
executes restoration there. Input changes instructions that those paths execute.
A successful prompt alone cannot demonstrate integrity. Persistent disk damage
was not established by the investigation or this maintenance work.

## Correction and ownership

| Bank 0 range | Owner and lifetime |
|---|---|
| 1C00h–1DFFh | Association code/state, live through file calls and cleanup |
| 245Ch–255Ch | Exclusive 257-byte public input buffer, through copy back |
| 255Dh–255Fh | Retained editor continuation jump |
| 2560h–2562h | History-initialization jump |
| 2636h–2675h | Reader installer validation/publication, 64 bytes |
| 2676h–2687h | Diagnostic-only free tail, 18 bytes |
| 298Ah–2A09h | Documented active reader record, unchanged 128 bytes |
| 2A0Ah–2A89h | Documented staging record, unchanged 128 bytes |
| 2A8Ah–2AAEh | Reader installer fetch/error helper, 37 bytes |
| 2AAFh–2AB2h | Diagnostic-only free tail, 4 bytes |
| 3C3Fh–3C73h | Reader installer entry/user helper, 53 bytes |
| 3C74h–3C80h | Diagnostic-only free tail, 13 bytes |
| 3C81h onward | Existing private link declarations and retained descriptor |

The installer is split only at existing control-flow boundaries, adding one
unconditional jump. It never executes from either reader record or from the line
buffer. Thus no scratch borrowing or exclusion assumption is needed. A trusted
reader retains its documented file format, origin, staging address, validation
and publication behavior. The first proposed contiguous installer would have
reused the documented staging record; that experimentally tested layout was
superseded before submission to avoid a compatibility change.

Both editor jumps move together. The Bank 2 editor return and shell initialization
path are retargeted. The binder's private-worker operand fixup follows the moved
continuation, rather than modifying the input buffer. The selector enters the
new installer entry. Assertions check original caller sites and exact piece
sizes; the existing per-bank placement checks reserve both reader records and
all 257 buffer bytes. Build staging rejects an unmatched composition before
changing sources; matched staging and the rejection path were checked. B2STAT touches only the three remaining free tails (35
bytes), never input or retained code. Neighboring retained history starts above
the moved jumps and the descriptor follows the installer tail; neither is lent
to input. Public BDOS input retains its existing non-reentrant implementation.

No bank, TPA reservation, resident MMS expansion, RSX admission reduction or
firmware change is introduced. Separate reassembly verifies all 20 composed
images and their matching CCP/B2 checksums. Common resident and MMS component
bytes match released media exactly. The existing seven-slot directory and TPA
limits remain asserted. New VER, default RCP and BANKED.TXT identify 1.5.1;
independent core/utility banners retain their existing versions.

## Validation evidence and limitations

The [qualification tools](../../tools/association151/README.md) provide the exact
build and test entry points. Evidence is stored under
[evidence/association151](evidence/association151). Input tests compare counts,
file operations, original A4 return and the next VER response. Observers compare
all 512 overlay bytes, permitting only documented data-state transitions. Cases
cover direct/associated execution, empty/short/full lines, paced editing,
repeated input, RET, JP 0, Ctrl-C, cross-drive input and transactional SUB queues.
The retained release fixtures exercise reader installation and refusal, CPX
state/rollback, nested shells/ECP, MMS transfers, TCAP, seven optional services,
maximum COM and oversize refusal. All 81 input/queue cases passed (73 input cases plus eight queue cases),
including 230 complete overlay snapshots and 92 snapshots of the adjacent jumps.
All 38 retained release-fixture invocations passed. The input checker verifies
all eight native direct/association pairs, expected counts, exact saved drive/user
bytes, the permitted S-fixture queue transition and byte-identical retained jumps.
Separate BDOS queries confirm the restored drive and user in the cross-drive,
neighbor-boundary and queue cases. Active ANSI-console input passed on both TCAP
profiles. Those assertions did not cover a retained SHLL continuation caller. Independent
review later found that the shell overlay still bound PENDING to 248Dh, inside
the new input buffer. That is a release blocker for fa9411c0 despite the passing
initial campaigns. The matched staging path now retargets that caller to 255Dh;
renewed ordinary shell-after-input and package qualification are required.

The retained regression campaign used the corrected layout before the version
label update. Every one of its 20 images has identical boot tracks and directory
entries to the versioned build; precisely ten bytes per image differ, confined to
RCP.CPX, VER.COM and BANKED.TXT. The versioned images received the fresh 81-case
input/queue campaign, including both resident VER and transient VER /V. The
[version binding](evidence/association151/version-binding.json) records both sets
of image hashes. The separately reassembled final images and resident component
comparisons are in [layout.json](evidence/association151/layout.json).

Two test expectations were corrected during qualification. Function 10 stores
Ctrl-C when a line is nonempty; the cancellation fixture now types eight
characters, clears them with Ctrl-U and then aborts the empty line. TCAP ANSI
scrolling does not emit a literal newline, so the version check matches the
complete expected version text through the terminal decoder. A simulator logging
environment requirement and the legacy AUX fixture's host executable requirement
were also resolved before the retained campaign. These fixture corrections did
not change guest OS code. The final evidence checker passed all collected cases.

These are developer emulator checks, not independent assessment or hardware
qualification. They establish no interrupt-latency or sustained-stream guarantees.
Full distribution ZIP/installer/upgrade and combined-selector media qualification
remain release work; this change qualifies the eight emulator profiles and 20
composed images. No distributable release has been uploaded.
[EDR-1173](https://github.com/CPMArchives/BetterCPM/blob/6b60eade875f89dffb5ecf6c007b83779a113dd0/docs/engineering/decisions/accepted/EDR-1173.md)
records the layout and compatibility decision. See the later
[release qualification](../releases/BANKED-1.5.1-QUALIFICATION.md) for package results.
