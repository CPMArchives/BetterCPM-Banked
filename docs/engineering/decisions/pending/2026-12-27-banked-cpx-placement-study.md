# Compare a shared CCP bank with a dedicated CPX bank

Subject: BetterCP/M Banked dynamic CPX 2.0
Category: Memory placement and feasibility
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 27 December 2026. Owner approved Phases A and B on cpmsim and emulated RomWBW with 63K TPA, 62K fallback and at most 512 bytes of fixed MMS code. Trial layouts and measurement methods are implementer choices.
Related: EDR-0050, EDR-0158, EDR-0159, EDR-0256, EDR-0257, EDR-0258

## Context

The shared CCP slot has eight bytes left after its checksum. The operating system also uses other parts of the private bank. Earlier estimates predated current command processing and storage. The reference RCP and HELLO need 8,358 bytes before alignment. Keeping a full transient area precludes leaving the sole package copy there.

## Decision

Test both placements with the existing PROMPT descriptor first. Use a 256-byte trial window at 4F00h for a direct HELLO or a mirrored bridge to a dedicated bank. In the latter case exercise the copied CCP dispatcher, RCP VER and HELLO. Measure MMS by excluding a physical bank from allocation at initialization on disposable images. This refines the evidence behind EDR-0258. It neither approves a minimum memory change nor assigns ownership of MD0.

## Alternatives

A direct handler avoids cross-bank calls and works for HELLO. Even ideal repacking of the counted components leaves less than the raw pair needs. A reduced RCP, overlays or moving OS services could change that result. A dedicated bank simplifies placement but depends on an extra bank or explicit reclamation. Requiring MMS everywhere would exclude existing configurations. A disk-only reload would depend on removable media.

## Reason

The dedicated trial exercises real relocated code through the CPX chain while keeping the full program boundary. Retaining the original CCP as a control isolates placement from a complete CCP move. A limited console relay tests the bank transitions without selecting a permanent BDOS interface.

## Consequences

Prefer the dedicated bank for further ABI work where ownership is established. Keep the fixed prompt and transient utilities available when it is absent. The deployment policy remains open. Preserve the stock firmware RAM disk by default. The seven-application-bank ROM is a separate laboratory comparison. A full file-service bridge, shell ownership, independent removal, failed initialization and the behavioral tests of EDR-0257 remain outstanding.

## Evidence

See docs/engineering/evidence/2026-12-27-cpx-placement/README.md and results.csv. Emulator evidence only. This candidate replaces the discussion proposal under the same slug for consolidation. No released binaries changed.
