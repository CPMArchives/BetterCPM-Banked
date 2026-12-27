# Conditionally accept declarative registration with controlled initialization

Subject: Banked RSX 2.0 device registration Q1.1
Category: Architecture and feasibility
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-27, Banked 1.3 development, owner conditionally accepted Option E for isolated investigation

## Context

EDR-0375 identifies RSX device support and EDR-0016 requires explicit binding. The previous LIST experiment used a fixed service name. The selected RTC, SIO and CTC tests require discovery of available units while avoiding conflicting use of hardware. The constraints are 512 bytes resident for MMS, 63K TPA and a 62K fallback on cpmsim and RomWBW.

## Decision

The owner conditionally accepted a versioned declaration checked by the manager, followed by resource reservation, controlled initialization, validation of the units reported and publication only on success. The implementer tested trusted single providers under serialized foreground management. A failed initializer or invalid unit mask calls an undo entry before releasing the tentative claim. Logical binding and a public binary format remain undecided.

## Alternatives

Fixed BIOS slots are cheap but constrain device classes. External definitions can drift from the binary. Executable registration alone learns requirements too late for preflight. Declarations alone cannot report actual channels. The trial uses three approved nonoverlapping ranges instead of a general range allocator. It declines group registration and preserving reload of drivers until rollback can cover the full transaction.

## Reason

Staging in the existing admission path preserves its checks, directory and visibility boundary. A manager-side claim prevents a provider from registering itself through recursive BDOS calls. An absent-device control exposed a false positive on zero seconds, so the experimental RTC probe now checks for a valid nonzero calendar month.

## Consequences

The BASIC experiment occupies 276 bytes in bank 2 with no change to the fixed MMS budget. It consumes an experimental capability value and uses a private lease address. Neither is a public allocation. SIO is a fixture due to console overlap. No physical devices, arbitrary third-party drivers, interrupt owners, failed undo, concurrent changes or firmware arbitration are qualified. Reconsider integration if space conflicts, call overhead or service lifetime requirements invalidate this layout.

## Evidence

See study/registration/README.md, the six guest logs and the registration sources in this change against the PR #98 baseline. The original LIST hook is excluded. Results are implementation evidence awaiting independent assessment.
