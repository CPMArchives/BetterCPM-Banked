# Separate application input from live association restoration

Subject: Banked 1.5.1 association and buffered input
Category: Memory ownership and maintenance
History: Proposed
Implementation: Implemented
Assessment: Under review
Record: 2026-12-31, Banked 1.5.1, owner-authorized maintenance implementation; merge and publication withheld

## Context

The released 1.5 staging rule puts the 257-byte public Function 10 buffer at 1CFFh inside the association overlay at 1C00h–1DFFh. Returning from association entry does not end the overlay lifetime: file redirection and operating-environment restoration still execute there. Incident PR #148 contains 32 observations and a capacity experiment, rather than a qualified repair.

## Decision

The owner authorized a focused maintenance correction from the released banked-v1.5 tag, retaining the existing bank count, TPA, MMS size, seven RSX admissions, firmware and command-reader interface. The implementer places the public input buffer at 245Ch–255Ch, the editor continuation at 255Dh and history-initialization jump at 2560h. The installer is reassembled as three pieces at 3C3Fh (53 bytes), 2636h (64 bytes) and 2A8Ah (37 bytes), with one additional unconditional jump. Both documented reader addresses remain unchanged: 298Ah for the active 128-byte record and 2A0Ah for the staging record. No input/installer scratch sharing is needed. The diagnostic relinquishes the occupied spans and retains 35 bytes of genuinely free tails. Placement and caller assertions reject incompatible layouts. Version identification in newly built VER, the default RCP and BANKED.TXT is corrected to 1.5.1. Command-reader retirement and the 1.6 programme remain excluded.

## Alternatives

The old 4EFFh input buffer conflicts with retained CPX state. Reloading the association only on return cannot protect intervening file calls. Additional banks, TPA reservation, larger MMS and fewer RSX admissions conflict with owner constraints. The initial contiguous-installer candidate consumed the documented 2A0Ah staging record. It passed preliminary input tests but was superseded before submission to preserve the stronger compatibility guarantee. Retiring the reader would change an existing interface and belongs to the separate 1.6 work.

## Reason

The association needs exclusive storage through its final cleanup, while public input needs 257 contiguous bytes through the copy back to the application. Repacking existing private CCP machinery satisfies both without changing the documented reader records. The installer remains live while reading and validating its input, so it occupies neither the active reader record nor the staging record. Splitting at existing control-flow boundaries adds only one jump on infrequent reader installation and avoids weakening compatibility.

## Consequences

All relocated jumps and callers, the shell initialization path, reader selector and installer must move together. The composed CCP checksum and B2 checksum must be rebuilt as a matching set. A mixed host or B2 segment is unsupported. The buffer ends immediately before the relocated continuation; tests must cover full input, subsequent editor operation and retained neighbors. This is an implementer proposal under qualification, not independent assurance or acceptance of residual risk.

## Evidence

[Incident investigation](https://github.com/CPMArchives/BetterCPM-Banked/pull/148),
[immutable investigation](https://github.com/CPMArchives/BetterCPM-Banked/blob/bff40297f89ee28d9659e0cd3173d3768cea5efd/docs/engineering/2026-12-31-banked15-association-line.md).
The original 13-image capacity and 32 recorded observations were checked against
the evidence. Initial developer campaigns are superseded by the later retained
SHLL caller finding; they are not current qualification.

The [corrected release qualification](../../../releases/BANKED-1.5.1-QUALIFICATION.md)
pins product source 15025239a52890595104f8063cd0a9e5e1f5dda0. Fresh independent-agent
review reproduced all 20 images and all six ZIPs byte-for-byte, finding no
unresolved concern within its bounded corrected-code/build/package scope.
Coordinator runtime passed 81 input/queue cases, 24 ordinary SHLL-after-input
cases, 38 retained regressions, 24 native install/upgrade combinations and the
standalone/slice/browser/launcher/SDK campaigns. The final aggregate gate passed
with exact case sets and source/image/archive binding. No human organizational
sign-off, central register admission, merger or publication approval is claimed.

## Subsequent assurance and package work

The owner authorized fresh independent-agent assurance and complete package
qualification for PR #150 while preserving the merger/publication hold. The
first review identified a missed retained SHLL PENDING binding: it still named
the old 248Dh continuation, now inside the new buffer. Initial passing tests did
not establish that path's correctness. The staging rule now binds SHLL PENDING
to 255Dh, and the layout audit checks the actual installed overlay. Ordinary
SHLL command execution after buffered input is included in the completed qualification.

The first review session ended before a final assessment. A separate fresh
reviewer assessed the corrected code and package integrity within a bounded
static, reproducibility and package-integrity scope. No human or organizational
assurance sign-off is implied.

The package implementer chose checksum-verified published 1.5 kits as six
preservation templates, replacing system/provider images from the corrected
20-image catalog and rebuilding both native slice formats and installer pairs.
The historical 1.5 recipe is unchanged. The new recipe requires a clean pinned
source revision and exposes its output only after complete assembly. Non-system
standalone slices, runtime sources, firmware and existing SDK interfaces remain
preserved. Full installer, upgrade, selector, launcher and archive checks
completed and the aggregate evidence gate passed. The new decision still requires
central register intake before the strict release check can pass.

## Assessment evidence

Fresh independent-agent review of corrected source 15025239a52890595104f8063cd0a9e5e1f5dda0
is complete for layout, retained callers, reader compatibility, full source
rebuild and deterministic package integrity. The [revision-bound report](../../../releases/evidence/banked-1.5.1/independent/report.md)
records no unresolved finding within that scope. It independently reproduced
all 20 images and all six ZIPs. A [static qualification-recipe addendum](../../../releases/evidence/banked-1.5.1/independent/qualification-review.md)
records two harness assertions strengthened by the coordinator. Runtime tests
remain coordinator-owned; the completed aggregate result is PASS. The first
review's retained-caller finding is recorded above; its incomplete session is not a completed assessment.
This records another reviewer's bounded evidence; no human or organizational
assessment status, residual-risk acceptance or release approval is assigned.

The reviewer also assessed the coordinator's evidence harness. It identified
assertions needing stronger case identity and source/archive binding; these are
qualification-harness findings, not new guest defects. Final collection must
require exact case sets, corrected catalog hashes for input/queue/regression
media, the independently reproduced six-archive manifest and provenance, and an
exact unpacked-file comparison. It must reject missing statuses and stale or
path-bearing output, staging a fresh evidence directory only after all checks
pass. Runtime results remain separate from the reviewer's static observations.
