# Test separate CPX state through the existing shell service route

Subject: CPX state and resident services
Category: Command processing
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-28, Banked, owner authorized investigation of capacity, access and lifetime on both emulators

## Context

The private CCP resolver supports NDR only. An extra bank competes with RAM disks and tasks. PR #115 demonstrated profile compaction with a single byte per entry.

## Decision

Retain reconstruction and existing carriers. Engineering chose an isolated optional service, the internal resolver and the same dispatch route as the shell overlay for this trial. Use explicit test keys and a profile byte to distinguish package lifetimes. This is not an allocation of public identifiers, a production ABI decision or a change to EDR-0257.

## Alternatives

A dedicated bank remains deferred for this investigation following PR #116. Inline values have little room. MMS alone excludes plain boots. A new gateway would have to fit an already constrained common region.

## Reason

One service can hold independent declared values outside the full transient area while an ordinary program checks the same bytes. This tests whether the storage and access mechanisms work together.

## Consequences

An optional service consumes one admission. Private addresses are build-specific. Replacement, failure atomicity and shell identity require explicit tests. No release change is authorized.

## Evidence

See the [experiment](../../evidence/cpx-provider/README.md) and Banked PRs #112, #115 and #116.

## Experimental refinement

Using the cooperative frame sequence alone reproduced stale counters after the SHLL provider was removed and reinstalled on cpmsim. The trial therefore qualifies the sequence with the current SHLL admission ordinal and keeps root independent. Repeated nesting, service reload and ordinary depth reuse exercise that choice. It relies on the existing rule that admission ordinals are retired until cold boot. This evidence does not authorize consuming bytes from arbitrary shell frames. A production owner mechanism remains open.
