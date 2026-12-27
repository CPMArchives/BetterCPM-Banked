# Measure capacity for multiple simultaneous command extensions

Subject: BetterCP/M Banked dynamic CCP and CPX 2.0
Category: Requirements and feasibility
History: Accepted
Implementation: Not established
Assessment: Unassessed
Record: 27 December 2026. Owner clarification of the placement study objective. Measurement details are proposed by the implementer.
Related: EDR-0050, EDR-0257, EDR-0258

## Context

The placement trial used RCP and a small demonstration package. Their combined size describes that experiment. Neither that pair nor RCP alone defines the production capacity requirement.

## Decision

Determine whether a replaceable CCP can support multiple dynamically installed extensions at once. RCP is one reference workload. HELLO is only a test fixture with no production residency or maintenance requirement. Retain the independent load, dispatch, survival and unload tests of EDR-0257. No specific package count beyond multiple, expansion budget or bank placement was chosen.

## Alternatives

An RCP-only fit cannot answer the question. A fixed allowance equal to HELLO would make an arbitrary test size the capacity target. Counting a built-in PROMPT as a second dynamically installed package would miss independent loading.

## Reason

The command environment needs to accommodate different combinations of extensions. A successful demonstration with a tiny package provides limited evidence about the space available for others.

## Consequences

For each layout report total usable capacity, per-package overhead, simultaneous package count for stated sizes and largest additional load after RCP. Account for alignment, fragmentation, workspaces and peak loading costs. Exercise independent removal and failed loads while other packages continue to work. Retain 63K TPA, 62K fallback and the 512-byte fixed MMS limit on cpmsim and RomWBW.

## Evidence

Banked PRs #82 and #84 demonstrate placement and limited cross-bank execution with prearranged images. Their helpers remove the trial chain as a unit. Dynamic multi-package capacity and independent removal remain unproved.
