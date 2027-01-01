# Preserve fixed service veneers while separating their source owners

Subject: Banked 1.6 stable-address application, execution, recovery and session separation
Category: Architecture and build boundaries
History: Experimental
Implementation: Implemented
Assessment: Unassessed
Record: 1 January 2027. The project owner authorized autonomous stable-address source separation with all architectural constraints retained, reconciliation of the 1.5.1 control when available, and merger/publication on hold. Source organization, internal symbolic names and build checks are implementer choices within that scope. No production acceptance is implied.
Related: EDR-0278, EDR-0432, EDR-0861, EDR-0881, EDR-1103, EDR-1108, EDR-1167

## Context

The execution/return study found application adapters, execution integrity, warm return, startup and loader error wording mixed in one source unit. Physical slots and published vectors are tight. Separately, the 1.5.1 correction is moving buffered input away from a live association overlay and changing retained CCP placement; its committed candidate is not yet independently qualified.

## Decision

Retain the nine fixed console veneers, five launch veneers and physical instruction order. Separate four logical owners into six ordinary include fragments, with declared exports/imports checked by the command build. Restrict application and integrity sources from command-private dependencies. Replace repeated numeric console entries with eight-significant-character symbolic names, and name the existing association return, installed MMS cold hook and driver replay operations. Adapt existing staging and setup-test consumers to their actual owner files; add no runtime abstraction.

Use released 1.5 as the byte-comparison reference and test compatibility separately with maintenance candidate ccb716f091a49939e871e58a37418431409f913a. The input-placement locator moves to its new source owner while the correction itself stays unchanged. This experiment does not incorporate the repair into the product delta. Reconcile the final qualified maintenance revision before release use and repeat comparison if product inputs change. Keep reader retirement and earlier arithmetic/single-store experiments separate.

## Alternatives

Reordering the bodies by owner would change branch displacements, addresses and qualification scope. Macro-based emission or another source-extraction framework would add complexity where ordinary includes suffice. File separation without checked imports would leave accidental private dependencies unconstrained. Treating the old overlay-lifetime comment as valid would perpetuate a known false assumption. Automatically adopting a still-qualifying maintenance candidate would conflate architecture work with repair acceptance.

## Reason

Named operations and explicit source contracts remove hidden dependency assumptions without consuming another byte or changing the application path. Whole-image equality gives a stronger check of this source-only step than a small selection of repeated guest tests. Separate maintenance comparison establishes coexistence while preserving the repair's qualification boundary.

## Consequences

Twenty release-control images and twenty maintenance-candidate images are unchanged after separation. Eight profile ledgers retain TPA, seven admissions, fixed MMS ceiling, physical ownership and existing symbol addresses. Seven boundary tests and sixteen staged owner checks pass. The change claims no runtime recovery improvement, memory saving, new device-service guarantee or independent assessment. The primary release-control build still has the inherited 1.5 input defect and is not repaired release media. Merger and publication remain on hold.

## Evidence

[Implementation report and limitations](../../2027-01-01-banked16-source-separation.md), [paired build evidence](../../evidence/ccp16-source-separation/comparison.json), [reproduction](../../../../tools/audit16/separation/README.md), and the [preceding execution/return study](../../2026-12-31-banked16-execution-return.md). Source parent is fafbbb206c0d13ec4437aa19e7330a668415d064; release control is 6398a999e5fade09dd5a44f167126935dc84f333. The maintenance comparison is a developer build comparison, not qualification of that correction.
