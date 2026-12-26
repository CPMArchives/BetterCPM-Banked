# Conditionally adopt direct access to live storage rows for FDF qualification

Subject: BetterCP/M Banked 1.1 expanded cpmsim and RC2014 RomWBW
Category: Storage and memory placement
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. The owner concurred with the conditional recommendation and requested sector identity investigation. Production adoption and the encoding remain open.

## Context

The first shared-row trial covered two formats. Compiling a physical address list to record order loses the original sector numbers.

## Decision

Use direct lookup as the basis for further qualification. Investigate retaining sector information in the existing 128-byte drive row.

## Alternatives

Four private bindings limit the drive count. Reconstructing a temporary binding uses more storage and time. Both approaches still need the original sector numbers for general mapping.

## Reason

The recommendation cited 455 bytes for direct mapping against 651 for reconstruction and successful live reconfiguration on both platforms. The owner gave no separate rationale.

## Consequences

The original format qualification condition remains. Verify the BIOS calling path, recovery ownership and actual media before release.

## Evidence

See candidate 2026-12-26-mms-fdf-live-rows and tools/studies/mmsrows at 31c4bdf14068c5b43ca5d6b35239924343abf138.
