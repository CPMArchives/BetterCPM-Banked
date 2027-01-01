# Use Cromemco to test Banked portability without fixed common RAM

Subject: BetterCP/M Banked platform support
Category: Architecture
History: Accepted
Implementation: In progress
Assessment: Unassessed
Record: 2026-12-28, Banked development, owner direction on portability across machines. Evaluation method proposed by implementer.

## Context

The IMSAI and Cromemco emulators both use port 40h. IMSAI keeps the top 16 KiB common. Cromemco changes the entire address space. Its upper-half write broadcast during installation does not supply continuously shared writable memory.

## Decision

The owner made increasing portability by installing Banked on as many machines as practical a primary goal of the Cromemco port. Review this direction alongside the IMSAI portability candidate during central consolidation. No universal binary, interface or hardware minimum is approved here.

## Alternatives

A separate system fork for each machine can reach a prompt quickly but duplicates maintenance. Requiring fixed common RAM would exclude this Cromemco configuration prematurely. A runtime abstraction would need measured resident costs.

## Reason

Testing materially different memory maps exposes assumptions that a second machine with a similar mapper can leave hidden. A working port also supplies regression evidence for future changes.

## Consequences

Propose extending the cpmsim, RomWBW and IMSAI comparison with Cromemco. For each port identify where instructions, stack, mutable state and disk buffers reside before and after a switch. Document which changes require edits to shared code. Test application and MMS compatibility, warm recovery and disk transfers. Measure the 512-byte resident MMS budget, 63 KiB TPA target and 62 KiB fallback separately. Keep installation-specific broadcast behavior out of general requirements.

## Evidence

See BetterCPM-Banked PR #110 and tools/test_cromemco_banks.py for isolated full-map switching and a CPU copy. Compare tools/check_imsai_banked.py in the IMSAI study and the pending 2026-12-28-imsai-portability candidate. A production Cromemco boot and reuse across further machines remain open.
