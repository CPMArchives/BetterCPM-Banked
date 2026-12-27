# Test a replicated gateway on the emulated Cromemco Z-1

Subject: BetterCP/M Banked on Cromemco
Category: Platform feasibility
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-28, Banked development, owner requested port investigation, implementer selected diagnostic only

## Context

The Standard Cromemco work (EDR-0593) provides an RDOS bootstrap and serial test harness. Banked must also continue executing across changes of the entire 64 KiB address space. The pinned emulator exposes seven banks including bank zero.

## Decision

Reuse the existing bootstrap and test a position-independent routine at FD00h replicated by an installation-only write of 81h to port 40h. Restore ordinary selection before using private memory. Keep interrupts disabled and avoid stack operations outside the caller bank. Exercise a synthetic CALL 5 vector with a stack immediately below FD00h. This experiment leaves the production memory map open.

## Alternatives

A shared upper-memory stack would assume writes from each bank are visible in every other bank. The emulator broadcasts upper writes only with bank zero selected in broadcast mode. Changing the emulator would obscure whether the existing machine can run the port.

## Reason

Replicating the instructions lets the processor fetch the next instruction at the same address after switching. Register transfers permit data movement without assuming shared writable memory.

## Consequences

Every participating bank pays for the replicated instructions. Broadcasting after initialization could overwrite private data. Byte transfers impose two selections per byte and are a correctness baseline only. Preserve 63 KiB TPA as the target, 62 KiB as fallback and the 512-byte resident MMS ceiling. Actual BDOS calls, interrupt handling, warm boot, MMS accounting and fit remain unverified.

## Evidence

Run python3 tools/test_cromemco_banks.py --simulator PATH with the serial emulator built by tools/prepare_cromemco_emulator.py from z80pack 91fd28eb04e675c2127df88ed3f40675e15282e2. See cromemcosim/srcsim/simio.c mmu_out and simmem.h memwrt and memrdr. RDOS 2.52 loaded the diagnostic on the Z80. Distinct values survived reselection at 7FFFh, 8000h, C000h and FFFFh. A 128-byte record copied from bank zero to bank six at 7FC0h survived comparison in the destination and source verification after destination clearing. The stack sentinel survived. These results cover the emulator only.
