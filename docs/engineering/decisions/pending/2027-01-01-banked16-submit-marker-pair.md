# Validate the complete SUBMIT marker before interpreting session state

Subject: Banked 1.6 default SUBMIT reader and warm session
Category: Architecture and recovery
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 1 January 2027. The owner authorized the linked complement prototype and hard stop on disagreement. Encoding, placement and probes are implementer experiments. No merger, release, product adoption or risk acceptance is authorized.
Related: EDR-0861

## Context

A plausible wrong user can pass a range check. A changed phase can bypass repair, reach handoff or imply a cancellation obligation. The previous linked experiment retained only the primary marker.

## Decision

Keep the public behavior of the private activity byte at 004Ah and store its complete complement at 5860h. Reject mismatch and illegal states before phase dispatch, restoration, publication, cancellation and acquisition. Write the complement first and read back the pair. Stop on disagreement without choosing a winner. Retain the existing conditional user repair only for valid claimed pairs.

## Alternatives

A user-only encoding cannot detect a phase change. Blind correction has no basis for choosing a copy. Pairing every state, including idle, costs an extra store and permits a hard stop during an interrupted change.

## Reason

Distinct legal pairs differ in both bytes. A single changed byte of a stable valid pair cannot select a different valid state. The private reader returns the checked snapshot so the caller need not fetch a potentially different primary value.

## Consequences

This experiment borrows the completed cold installation check at 5800h through 5860h and restores the occupied command pool to zero before cold B2. Direct re-entry into retired code parks. Real cold reboot, replacement processors, stack headroom, performance and hardware need independent review. The package size and public ABI do not change. Coordinated corruption, stale valid state and damage to the source user or registers remain outside this guarantee. A disagreement may leave user zero selected at a hard stop.

## Evidence

The [report and fixtures](../../../../tools/audit16/pair/README.md) cover image layout, ordinary boots, restoration, split writes, redirected consumers and the installed validators. This study follows draft 160 at 719ec826.
