# Adopt hybrid file association lookup for qualification

Subject: Banked file association resolver
Category: Search policy and performance
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. The project owner selected Option C for qualification after the isolated comparison.

## Context

Repeated exact searches revisit the directory on misses. Enumeration can return unrelated extensions and can encounter lower-priority scripts first.

## Decision

Use exact lookup for an explicitly requested extension or a single eligible type. With multiple eligible types, enumerate the stem in each eligible directory. For scripts retain the best configured rank within the first directory containing a match. For documents collect all distinct eligible types in the requested or current area and report ambiguity. Preserve ordinary command priority, directory order and explicit restrictions.

## Alternatives

Exact lookup alone keeps code small but repeats searches for each missing type. Unconditional enumeration adds unnecessary work for a known type. Choosing by physical directory order would violate CONFIG priority.

## Reason

The hybrid keeps a direct path for known types and reduces repeated directory searches when several types are possible. Enumeration does not win every timing comparison.

## Consequences

Qualify the combined selector against live configuration and PATH, including search cursor and DMA preservation. This approval does not establish cross-user launch behavior, production placement or release readiness.

## Evidence

Banked PR 39, trial record a9413823c2fd4277c71cd671d78bf2936ea6e14a and paired observations 83e34f12601added295be15682504f664790c6f9. Separate exact and enumeration probes produced 320 expected lookup results and 12 maximum-size executions on cpmsim and emulated RomWBW at 62 and 63 KiB. The integrated hybrid remains to be qualified.
