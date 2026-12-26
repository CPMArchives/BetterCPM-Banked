# Test shell input in separate Bank 0 regions beside Phase F MMS

Subject: Banked ECP, MMS and nested shells
Category: Experimental memory layout
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Implementer choice for the owner-authorized joint study. Three levels remain the baseline and four a stress case.

## Context

The earlier XONE input hook occupied the Phase F one-shot guard area. Moving the guard or borrowing the prompt workspace failed during startup. The joint build must fit a 63K TPA and a fixed MMS component no larger than 512 bytes. EDR-0971 records the previous separation of ECP and shell transport.

## Decision

Use the existing acquisition jump after pending-command retrieval. Divide the test hook among small, separately checked Bank 0 regions. Retain the single XONE allocation and the same frame format for both depths. Enforce a lower admission ceiling in the three-level guest. Run the maximum COM and the Phase F public allocation probe before any frame pops.

## Alternatives

Reusing command data overlaps the guard. The previous prompt and early initialization placements failed. A new common allocation or a smaller TPA would change the constraints. Using four-level code and merely stopping at three would leave the three-level admission boundary untested.

The first depth-preservation routine at 12E1h worked on cpmsim but both RC guests returned without resolving the test command. The active RC warm-return stub starts at 12D8h and overwrites this address. Move the routine to 07F3h and compare the entire runtime patch region with the original image. The fixed MMS kernel stays unchanged.

## Reason

The joint fixture can exercise the whole dispatch path without relocating the CCP or MMS. Source and image checks are complementary. Zero padding in a disk image alone cannot establish runtime ownership.

## Consequences

This tests the selected disk profiles only. In particular, 0580h is used by a different FDF check profile. Reserve and check all ranges in the linker before any production proposal. A same-size manager overlay still has compatibility implications for other RSX clients. It is not a general recovery or ownership implementation.

## Evidence

[Four-profile study](../../evidence/2026-12-26-ecp-shell-mms/README.md). See also the [default CCP study](https://github.com/CPMArchives/BetterCPM-Banked/tree/36445d6ff53410e2402068a1e1d1e737f53d092a/docs/engineering/evidence/2026-12-26-ecp-hybrid).
