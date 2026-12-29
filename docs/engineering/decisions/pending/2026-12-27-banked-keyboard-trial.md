# Test a common console input filter with literal keyboard macros

Subject: Banked console and keyboard
Category: Compatibility and resource allocation
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 27 December 2026, Banked after 1.3, owner requested feasibility only. Trial choices by implementer.

## Context

A keyboard shortcut should work at the CCP and in unmodified applications including BIOS clients. The owner requires 63 KiB on cpmsim and RomWBW and a switchable Dvorak demonstration. No production ABI or release was authorized.

## Decision

Trial two private BIOS vector redirects in the existing system mapping. Check status without consuming input following EDR-0785. Use a transient to compare a directly linked filter with an optional jump table in the same mapping. Include reset entries for warm return and cancellation. Use source printable triggers before layout translation and emit their bodies literally. Keep controls intact and try a control-byte bypass. Inspect live bindings with a transient TCAP client.

## Alternatives

The prompt alone misses BIOS clients. A BDOS wrapper misses the CCP's private reads. The current leaf interface supplies no input callback. A dedicated bank competes with other work. Logical triggers move with the layout. Translating controls by position cannot recover keys already collapsed to the same byte.

## Reason

The common point lets delivered macro bytes participate in polling without a new common-memory gateway. Literal output bounds work and avoids cycles. Keep presentation outside the resident code.

## Consequences

The first apparent gap at 0E00h proved to be live disk scratch. The 4F00h area belongs to Function 10. Split the trial across the retired installation check and three short gaps instead. This preserves the 512-byte MMS slot. The test requires private addresses and is unsuitable for general deployment. Serial ambiguity, typeahead at command boundaries and concurrent system-bank reservations require explicit assessment. Exact screen recovery needs prior screen state.

## Evidence

See study/kbd on the trial branch based on a80c44368694d5fe33a685f59ad6a42bbab68de8, src/banked/public-bios.mac, src/ccp/ccp.mac and sdk/banked/README.md. Emulation only.
