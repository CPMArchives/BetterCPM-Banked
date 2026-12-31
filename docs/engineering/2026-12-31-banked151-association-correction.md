# Banked 1.5.1: isolate buffered input from live associations

This maintenance correction starts at released `banked-v1.5` (`6398a999`). It
contains no 1.6 redesign or command-reader retirement. Merge, publication and
release approval remain withheld. Developer qualification is in progress; this
report does not claim independent assurance.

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
all 257 buffer bytes. B2STAT touches only the three remaining free tails (35
bytes), never input or retained code. Neighboring retained history starts above
the moved jumps and the descriptor follows the installer tail; neither is lent
to input. Public BDOS input retains its existing non-reentrant implementation.

No bank, TPA reservation, resident MMS expansion, RSX admission reduction or
firmware change is introduced. Independent reassembly verifies all 20 composed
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
maximum COM and oversize refusal. Final collected results will identify completed
cases and any unresolved failures explicitly.

These are developer emulator checks, not independent assessment or hardware
qualification. They establish no interrupt-latency or sustained-stream guarantees.
No distributable release has been uploaded. The unnumbered
[decision candidate](decisions/pending/2026-12-31-banked151-input-ownership.md)
records the layout and compatibility disposition for engineering review.
