# Compare exact probes and ranked stem enumeration for associations

Subject: Banked command environment
Category: Lookup performance and compatibility
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner requested the comparison. Study author chose guest probes and proposes a lookup strategy for review.

## Context

Repeating BDOS Search First per registered type revisits the same directory. A wildcard type search returns files in storage order, which need not match CONFIG priority.

## Decision

Test one exact search per eligible type against Search First on a fixed stem with wildcard extension and Search Next in the same area. For scripts retain the best rank and stop at rank one. For documents retain all matching registered types to diagnose ambiguity. Propose exact lookup for one requested type and ranked enumeration for multiple eligible types. Keep the mechanism provisional.

## Alternatives

Exact searches are smaller and can find the preferred type immediately. Always scanning penalizes explicit requests and can enumerate unrelated same-stem files. Taking the first directory entry violates configured priority. Caching adds invalidation and volume identity concerns without evidence of need.

## Reason

Miss cost grows with the type count under repeated exact lookup. Enumeration can continue from the last match. Neither call count nor directory order alone determines the best implementation.

## Consequences

The script search bodies measured 38 and 90 bytes respectively. The document search bodies measured 36 and 77 bytes excluding an 18-byte common bit-set helper. These independent deltas are transient and not additive. The scan depends on preserving the search cursor and DMA until classification finishes. Do not assume a legacy handler can open a selected remote file.

## Evidence

The study uses the isolated association images from PR 34's trial, with the original source baseline 9d3dea7f. The older ECP placement is excluded from any production recommendation. Current Banked main 6e72ce14 records a newer ECP and file workspace experiment. Test ranges represent A0 through A2 on one drive rather than live PATH parsing. Hardware, denied access and coexistence with the revised ECP and shell remain unqualified.

On the four emulator profiles a five-type script miss required five exact Search First calls or one wildcard Search First. A three-area miss with two types required six or three calls. A preferred ZEX stored after SUB required one exact call or two scan calls. For eight same-stem files including one eligible document, two exact calls competed with nine scan calls. Search Next continues from the previous entry. The call count does not measure disk reads. The five-type miss consistently favored scanning in these two-order timing samples. Dense-stem timings varied by profile. The evidence supports comparing the hybrid policy under real workloads before fixing the implementation.

Across cpmsim and emulated RomWBW at 62 and 63 KiB, 12 script and 8 document cases per profile, two methods and two orders gave 320 expected results. All four executed BIG directly and after each search method selected the fixture target, 12 boundary witnesses. The test returned a fixed BIG launch after validating EDGE.SUB rank and area. It did not run a remote script. The 63 KiB five-type script miss averaged 3.19 versus 0.75 ms on cpmsim and 4340 versus 894 ms on RomWBW. For two eligible document types both present, exact beat enumeration on all four. These host observations include terminal transport and concurrent simulator load. They are not hardware estimates.
