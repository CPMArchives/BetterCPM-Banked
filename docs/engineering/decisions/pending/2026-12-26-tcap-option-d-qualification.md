# Test prevalidated personality replacement and a shared terminal gate

Subject: Banked TCAP Q2.1.4 Option D
Category: Architecture and qualification
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner authorized isolated qualification after merging the two installation studies. The gate, version, memory placements and fault injection are implementer choices for the experiment.

## Context

The first private ANSI trial discarded an active personality when replacement failed. The modular subsystem needs one owner per display, separate protocol and capability interfaces, and continuity across legacy I/O, warm starts and ordinary RSX use. The Banked limits are 512 resident MMS bytes and 63 KiB TPA on each target.

## Decision

Test a manager with one 1536-byte private slot. Check the whole candidate before changing the binding. Save the old slot to a second buffer in the installer transient, copy the candidate, check its input stream again and restore the previous bytes and binding after a simulated failure before activation. Exercise paired Function 182 discovery through a single reserved S7 entry. Use experimental major 127 for both IDs to keep the existing TCAP 2.0 helper from accepting a different calling convention. Retain the EDR-0108 and EDR-0269 boundaries. No final service allocation or compatibility change is approved.

## Alternatives

Keeping only BASIC on failure was observed in PR #60. Two live execution slots would reduce rollback copying but require another reservation. A normal leaf cannot host these complete images and their platform calls. A dedicated public gate or a Banked adapter that preserves all seven existing leaf ordinals remains open. Advertising the Standard versions without the specified direct ABI and caller-visible facts would mislead clients.

## Reason

A fixed entry lets the provider change without moving the gate or keeping the installer resident. The transient holds both images only during selection. The S7 trial makes the ordinary service capacity cost measurable. Restoring old bytes allows a forced failure after overwrite to be distinguished from refusal before mutation.

## Consequences

The test sacrifices one ordinary ordinal, uses tightly packed private fragments and trusts the synchronous installer's scratch. It does not establish full display rollback after emitted output, recovery from interrupted copying, integrity of arbitrary third-party images, or safe ownership on other profiles. Recheck discovery, duplicate IDs, stale bindings, loader reuse and stack bounds before any production selection.

## Evidence

See tools/studies/tcapd, the merged studies in PRs #57 and #60, docs/engineering/TCAP-Direct-ABI.md, src/utilities/common/tcap2.inc, src/banked/rsx-package.inc and the MMS 63 KiB layouts at 3108b466. Emulator evidence and scope limits are in the study README. This is implementer qualification only.
