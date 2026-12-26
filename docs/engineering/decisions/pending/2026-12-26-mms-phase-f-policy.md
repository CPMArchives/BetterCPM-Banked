# Keep deployment state separate from drive assignments

Subject: BetterCP/M Banked 1.1 CONFIG and MMS on cpmsim and stock RCZ80_std
Category: Deployment policy
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 26 December 2026. Implementer recommendation under the owner's Phase F assessment brief. Adoption remains open.

## Context

The cpmsim RAM disk coexists with MMS. The stock RC profile repurposes detached MD0. A disk assignment, edition signature or saved preference cannot prove that a live memory pool exists.

## Decision

Propose transient CONFIG status based on live discovery, separate from drive selection. Keep ordinary builds available, automatic initialization on the selected cpmsim build and explicit session-only claims on the disposable RC profile. Keep recovery independent of the decision to claim. Check matched startup files during packaging. Preserve EDR-0254 ownership requirements.

## Alternatives

Saving a persistent MD0 takeover could overwrite data after a media change. Repurposing M would confuse a logical drive with a physical provider. An automatic detach could lose an unrelated disk binding. Disabling MMS on every RC image would discard the working opt-in experiment.

## Reason

Availability changes at runtime. Recovery and activation have different effects. Reusing the existing transient installer avoids another owner of the claim protocol and leaves the resident limit intact.

## Consequences

The RC operator must opt in again after cold restart. Public discovery alone cannot distinguish every reason for unavailability. Persistent policy, a split MD0, new saved fields and deployment on other firmware need separate evidence. No production default changes here.

## Evidence

See docs/engineering/MMS-PHASE-F.md, tools/studies/mmsphasef and src/banked/mms/phase-e-results.txt. Physical behavior remains unverified.
