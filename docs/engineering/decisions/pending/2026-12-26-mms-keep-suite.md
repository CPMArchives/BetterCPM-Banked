# Retain all fifteen MMS services for the integration study

Subject: BetterCP/M Banked MMS on cpmsim and RomWBW
Category: Service scope
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner direction. Provisional scope for measurement.

## Context

Separate Q6 and Q9 builds gave different costs for service removal. Q9 did not implement the whole suite.

## Decision

Keep ALLOC, FREE, READ, WRITE, COPY, FILL, RESIZE, RESERVE, TRANSFER, FREEALL, INFO, QUERY, MAXALLOC, MAP and UNMAP together for now. Test against the 512-byte fixed slot and 63K TPA goals in isolation on both platforms.

## Alternatives

Dropping COPY and FILL or moving them to clients could save banked space but changes the common contract. Removing RESIZE as well would increase the client burden. Defer cuts until integrated costs are known.

## Reason

The owner requested a combined measurement before reducing services. MAP and UNMAP remain mandatory.

## Consequences

A fit must account for working state and shared code. This decision leaves Q10 and final placement open.

## Evidence

See the service-size candidate of 26 December, tools/studies/mmssize and tools/studies/mmsintegrate.
