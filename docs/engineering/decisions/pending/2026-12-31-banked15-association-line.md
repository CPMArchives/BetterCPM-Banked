# Preserve association return state across application line input

Subject: Banked 1.5 buffered input and file associations
Category: Reliability
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 31 December 2026. The owner requested release-impact and correction analysis. The developer proposes separate maintenance work. No release decision has been made.
Related: EDR-0861, EDR-1167

## Context

The command processor returns from association entry before the application starts. The overlay remains live for file operations and restoration. Function 10 writes into the same Bank 0 addresses. An ordinary associated handler can complete file work and then lose the prompt on both supported platforms.

## Decision

Treat the association as live until cleanup commits. Propose a focused correction based on released 1.5 independent of the 1.6 redesign. Test separating the 257-byte input buffer from the association by repacking private CCP space while keeping the live reader address and existing application contracts. The experiment checked assembly capacity only.

## Alternatives

A shorter maximum line breaks the application contract and ordinary short input already causes failure. Reloading only at warm return leaves earlier file calls exposed and risks losing modified state. The old console workspace now contains CPX machinery. Removing reader support would change product behavior and is unnecessary for the first capacity experiment.

## Reason

Matched release-media controls, traced restoration and the failure on both ordinary and explicit warm exit identify a live ownership conflict. A successful prompt alone can conceal an overwrite.

## Consequences

Protect line input through completion and association state through abort, interrupted cleanup and queue publication. Prove mutual exclusion of reader installation and line input before sharing scratch. Verify all editor references, optional offline command processors, checksums and recovery paths. Retain the existing TPA, MMS, storage, admission, bank and firmware constraints. Require independent requalification before release.

## Evidence

[Incident report, reproduction and limitations](../../2026-12-31-banked15-association-line.md). The proposed correction has not been integrated or executed.
