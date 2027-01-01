# Banked 1.6 — separate fixed-address service ownership

**The console component now has explicit application, execution, recovery and session source owners, with the same assembled instructions and addresses.** Existing callers use named veneer entries. The build rejects undeclared or private cross-owner dependencies in the separated bodies.

This implements the stable-address source step of the [execution/return study](2026-12-31-banked16-execution-return.md), under the project owner's authorization to proceed autonomously while preserving all architectural constraints. It is a development change, not a release candidate. Merger and release publication remain on hold. The separate 1.5.1 correction is not part of this product delta.

## What changed

`src/banked/console.mac` retains the nine existing jump vectors at 4C00h and explicitly includes these bodies in their original physical order:

| Source fragment | Owner and responsibility |
|---|---|
| `session-startup.inc` | Session composition, cold startup and banner |
| `warm-return.inc` | Return ordering, guards, cancellation and transient-context reset |
| `application-services.inc` | Private application adapters, drive login and public print/return conventions |
| `execution-checksum.inc` | Source-stream checksum accumulation for loading |
| `session-load-error.inc` | Command error wording and the existing rejection-to-cancellation route |
| `application-input.inc` | Public buffered input and private lookup adapter |

There are four logical owners and six fragments because the original instruction sequence interleaves them. Ordinary assembly includes preserve that sequence. No macro dispatch, new loader, extra component reservation or runtime registry is introduced. The input and output adapters explicitly share the exported `PRINTRET` conversion; private local labels remain private to their source contract.

`console-entries.inc` names the nine existing veneers. Execution, public dispatch and association paths import these names instead of repeating their numeric console addresses. Names fit the assembler's eight significant characters. The installed MMS cold hook and driver replay call also have explicit names at their existing addresses. Their instructions and platform-specific lifecycle are unchanged.

Profile adaptations now target the body they own: MMS startup, association return, driver replay, CPX input placement and startup personality. The command builder prepares the startup include explicitly. The existing assembler/include expansion and platform binding remain in use. Cold-setup fault injection and source inventories follow the moved body rather than silently losing their coverage.

Each body declares its owner, exports and imports. `check_console_owners.py` validates those declarations at command-profile assembly and can check staged sources separately. It rejects:

- Undeclared symbolic dependencies and imports of another fragment's private labels.
- CCP/CPX/variable-private imports in the application and execution bodies, even if added to an import annotation.
- Absolute CALL/JP targets that conceal an undeclared service dependency.
- Unexpected child includes, veneer/order changes and significant-symbol collisions.

These are source checks, not a complete call graph, linker isolation or a proof of runtime safety. Approved imports outside this component still require the underlying service contract. Platform transforms performed later retain their established responsibilities.

## Build results

[Machine-readable comparison](evidence/ccp16-source-separation/comparison.json) · [Reproduction](../../tools/audit16/separation/README.md)

| Comparison | Result |
|---|---|
| Full source-separation build against released 1.5 image manifest | 20/20 complete images identical |
| Source separation applied to committed 1.5.1 candidate, compared with a fresh build of that candidate | 20/20 complete images identical |
| Released profile component and memory ledgers | All eight unchanged |
| Maintenance candidate component, memory, admission, session, shell, split, common and entry-guard metadata | All eight paired profiles unchanged |
| Previously recorded maintenance symbol addresses | All retained |
| Owner checks on staged release and maintenance sources | 16 profile checks passed |
| Negative/positive boundary controls | Seven tests passed |

The profiles cover cpmsim and RomWBW, each in plain 63K, MMS 63K, MMS+TCAP 63K and 62K fallback. The 20 images include complete, driver and selected SIO media. Comparisons cover entire images, not only the extracted console component.

The compiled Function 10 stores and service arguments were checked separately: the release comparison uses 1CFFh, and the maintenance comparison uses 245Ch. This prevents an accidental comparison against two copies of released 1.5 from passing as maintenance reconciliation.

Exact image equality preserves all existing instructions, initialized data, executable overlays, embedded checksums and placement for each control. The metadata checks retain FD00h/F900h boundaries, seven RSX slots and the fixed MMS allocation at no more than 512 bytes. No additional bank, TPA reduction, firmware change, storage reassignment or command-reader retirement is included. No extra runtime call or bank transition is introduced by the source split or symbolic names. No memory saving is claimed.

There was no fresh guest campaign for this source-only change. Equality transfers the behavior of each control, including its defects and limitations; it does not improve the control's qualification status. Neither physical hardware qualification nor a new interrupt-service guarantee follows from these results. Independent assessment remains outstanding.

## Reconciliation with the separate 1.5.1 correction

The committed maintenance candidate available during this work is `ccb716f091a49939e871e58a37418431409f913a`. Its report still identifies developer qualification as in progress. The snapshot was read without changing the maintenance workspace or using its uncommitted qualification-tool edits.

For the compatibility comparison, the candidate's four changed product/build files were taken at that exact commit and built against the same seed as the release comparison. The separation patch was applied to a second isolated source tree. Only the input-placement staging locator needed manual reconciliation: its target changes from `console.mac` to `application-input.inc`. The maintenance buffer at 245Ch, moved editor/history continuations, reader records, installer layout and version labels remain the candidate's own choices. All 20 resulting images match its fresh control build.

The main 1.6 separation delta intentionally retains released 1.5's physical input placement as a comparison control. Its inherited overlap is documented in the staging source rather than justified by the old, false overlay-lifetime assumption. **Do not distribute or treat this branch's release-control build as repaired media.** The maintenance correction must be integrated from its separately qualified revision before any release use.

Once the correction has a qualified revision, repeat this paired build if any product input changed. Then reconcile that exact revision as the control for the next 1.6 experiment. This comparison is evidence that the present separation can coexist with the candidate; it neither adopts the repair for production nor accepts its remaining risks. PR #140 reader retirement remains separate and was not used as a 1.5.1 control.

## Architectural result and limits

Application console and execution-integrity bodies now have declared boundaries that exclude command-private symbols. Loader checksum use is a named operation. Loader rejection still carries the existing reason through the fixed veneer; command wording is explicitly session-owned. Recovery sequencing is visible in one body and its association-return dependency has a named import. The six pieces are therefore checked owners rather than arbitrary file partitions.

Runtime state ownership and cleanup behavior have not changed. The recovery body still calls the existing session warm/cancel operations. `PRINTRET`, `LOCALLOOK`, the session export appended by the builder and the established physical slots remain as explicit compatibility dependencies. This first step does not prove shell-independent recovery, repeatable filesystem publication or a revised continuation representation.

The next implementation study should isolate the minimum safe warm prefix from session resumption and express owner settlement outcomes through the existing named paths, beginning with the qualified maintenance control. Keep the association restoration ordering and existing early load-refusal path intact until their specific qualification gates pass. Consolidating live session records or changing bank placement remains later work.

[Decision candidate](decisions/pending/2027-01-01-banked16-source-separation.md)
