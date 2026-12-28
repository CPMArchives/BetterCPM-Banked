# Test fixed MMS reuse separately from physical pool mapping

Subject: Banked portability across cpmsim, RomWBW and IMSAI
Category: Memory architecture
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-28, Banked e18bb190, owner authorized the three-platform audit and retained limits. The implementer chose the isolated experiment. Production interfaces remain proposals.

## Context

The 512-byte fixed slot is full on cpmsim. RomWBW changes the upper page in the 63 KiB profile. The IMSAI has a stable upper 16 KiB and eight selectable banks. A single split and bank count cannot represent all three ownership and visibility models.

## Decision

Run the linear fixed allocator on the IMSAI by changing only the selector port and metadata bank in temporary assembly. Compare the two existing fixed components with their enabled disk slots. Test 62 KiB as the ordinary fallback separately from 63 KiB MMS. Propose describing mappings by role and lifetime at build time before altering production switch paths. Retain the existing workspace and interrupt contracts of EDR-1007 and EDR-1021.

## Alternatives

A new runtime dispatch table needs a size and timing case. A third private allocator would duplicate policy without first checking reuse. A selector-only port of the entire system would miss physical page arithmetic, ownership and recovery.

## Reason

The fixed allocator can be tested independently of discovery, physical data transfer, the installer and public entry paths. A known-good ROM or a successful floppy transfer alone establishes none of those contracts.

## Consequences

The IMSAI fixed component passed at 512 bytes with interrupts disabled. Bank 7 was a test fixture only. No permanent pool, RAM disk, gateway placement, platform ABI or interrupt policy is adopted. Preserve both working profiles while evaluating generated bindings. An integrated IMSAI boot and public MMS qualification remain necessary.

## Evidence

See docs/engineering/BANKED-PORTABILITY-AUDIT.md, tools/check_banked_portability.py and src/banked/imsai/allocator-probe.mac. The matched enabled slots used 512 and 506 bytes. Both existing platforms passed maximum and oversized COM checks at both limits. The IMSAI verified memory and FIF at both boundaries and the fixed kernel separately. The report identifies the mixed seed inputs and limits of the emulator runs.
