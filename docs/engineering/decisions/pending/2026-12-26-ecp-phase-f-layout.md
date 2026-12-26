# Preserve the Phase F startup guard during hybrid ECP trials

Subject: Banked command processor and MMS
Category: Placement and qualification
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, Banked. Implementer placement for the owner-authorized isolated 63K and 512-byte study. Extends EDR-0971 and EDR-0973.

## Context

The earlier XONE experiment put its code at the command buffers. Phase F temporarily uses that space to verify its startup utility. The ECP edit also adds a byte before the buffers. The current startup entry expects data at 3CF8h.

## Decision

Restore the Phase F command data address by omitting the unused maximum-length byte in this private build. Retain the length and all 127 data bytes. Keep the original startup guard, add a 16-byte input continuation after PSTYLE and use the remaining 88 bytes beyond the path bridge for observation. Compare maps and fixed bytes against unmodified Phase F builds. Exercise cold startup with and without its utility, the public allocation probe, mixed writers, cancellation and maximum transients.

## Alternatives

The earlier XONE transport collides with startup. An attempted hook at 1D00h reached the pager at boot. A second placement at 1718h overlapped prompt storage and repeated INFO. Relocating the guard to 1D02h stalled after the banner. The causes of the first and third symptoms were not isolated. Exclude these placements. Defer the four-frame XONE overlay to separate work.

## Reason

The comparison requires active MMS alongside the hybrid guard. The default command processor exercises typed and batch acquisition while retaining the Phase F source layout for the MMS guard and gateway.

## Consequences

The observer has no spare bytes in its assigned range. The context has four. No new common allocation is required. The test does not establish concurrent XONE support, production placement, a published ABI or compatibility with changing the command-buffer header outside these profiles.

## Evidence

[Build controls and guest checks](../../evidence/2026-12-26-ecp-hybrid/README.md). No hardware or physical RAM disk was used.
