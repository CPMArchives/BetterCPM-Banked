# Pursue the system-wide clipboard as a separate investigation

Subject: BetterCP/M Banked applications and MMS
Category: Product scope and qualification
History: Accepted
Implementation: Not established
Assessment: Unassessed
Record: 25 December 2026. The owner endorsed a separate clipboard thread and identified user appeal. The implementer proposed the test sequence and service alternatives. No release commitment.

## Context

The 2026-12-25-mms-q75-approval direction allows sequential programs to exchange data through a surviving owner. A clipboard can demonstrate the benefit to users.

## Decision

Hand off a system-wide clipboard investigation separately from core MMS. Explore repeated retrieval after producer exit. Leave command syntax, formats, placement and legacy input support open.

## Alternatives

Compare file-based utility access, native clients and controlled legacy input injection. Consider optional RSX placement against shell and core services.

## Reason

A user can observe useful data surviving multiple program exits without task switching. Separate development keeps publication policy out of the allocator.

## Consequences

The service needs a surviving owner, explicit replacement and cleanup behavior, session boundaries and compatibility evidence. Keyboard emulation can deliver commands to an unintended recipient.

## Evidence

See docs/engineering/BetterCPM-Banked-Clipboard-Handoff.md. No clipboard implementation or legacy application compatibility has been demonstrated.
