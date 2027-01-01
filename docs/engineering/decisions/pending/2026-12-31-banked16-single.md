# Test owner-side operations instead of a mirrored command environment

Subject: Banked 1.6 live table, history and stack movement
Category: Architecture
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 31 December 2026. Owner authorized the investigation. The split between parsing, planning and editing is an experimental developer choice.
Related: EDR-0074, EDR-1167, EDR-1170, EDR-1171

## Context

PR #144 still transports nearly all occupied bytes on a dense lookup. History shares the transfer window, so changing variables alone cannot retire it.

## Decision

Test reuse of the host identifier, lookup, alias and traversal code. Plan bounded edits before moving the suffix inside Bank 0. Transfer selected values, history and environment snapshots directly to their destinations.

## Alternatives

Keep PR #144, use per-byte bank switching, or borrow the 1C00h overlay for scratch.

## Reason

Existing host routines can use raw pointers. Per-byte switching increases mapping traffic. Overlay reuse would introduce new ownership obligations.

## Consequences

Overlap direction, zero tails, stack peaks and interrupted transfers need explicit checks. No deployment is authorized.

## Evidence

[Developer comparison](../../2026-12-31-banked16-single.md).

## Refinement

The initial movement experiment left the shell link with access to private record fields. The developer separated dispatch policy, environment operations, storage, history and platform transport into explicit source and link responsibilities. Keep the split physical implementation private and avoid a public replacement or extension API. A logical owner need not occupy a single bank. The service still has a private cross-bank edit plan.

The first direct snapshot implementation always transferred 256 bytes. Retain bounded push and a full restore. Retiring the transfer loop removed implicit firmware calls. Add an explicit RomWBW service opportunity for a used span of at least 64 bytes after validation. Test these choices against PR #144 and the release. Use identical image comparisons to separate source restructuring from runtime changes. The developer recommends further integration study only.
