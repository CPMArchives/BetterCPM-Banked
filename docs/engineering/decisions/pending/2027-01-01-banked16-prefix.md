# Enforce the machine recovery prefix independently of the shell

Subject: Banked 1.6 machine recovery and session settlement
Category: Architecture and build boundaries
History: Experimental
Implementation: Implemented
Assessment: Unassessed
Record: 1 January 2027. The owner authorized isolation at stable addresses with enforced dependencies, identical images and retained constraints. Fragment boundaries, checks and test procedure are implementer choices. No authorization to merge, release or accept recovery risk.
Related: EDR-0002, EDR-0030, EDR-0861, EDR-1103, EDR-1108, EDR-1167, EDR-1173

## Context

The preceding warm study found that an early load refusal reaches shell cancellation before the ordinary shell handoff. The former recovery source could import command state and shell code even for the guard checks. A check of declared symbols alone would miss hard-coded addresses and dependencies introduced by the driver build.

## Decision

Give the shared AGAIN prefix its own source and restrict its instructions and operands to the current machine checks. Keep the abort adapter before it, guard failures and shared CLEAN at their original locations, and settlement and handoff in session source. Validate both direct and replay variants. Independently assemble the prefix without any shell definitions and compare it with the corresponding bytes in the verified image. Require full image equality against each control separately.

## Alternatives

Merely annotating the old combined body would still permit recovery to access shell symbols. Moving cancellation or adding a new callback or jump would change the code before active queue and abort behavior were established. A general assembler or dependency framework would add unnecessary complexity to nine instructions.

## Reason

Assembly without a shell symbol table demonstrates a real build boundary. Fixed fall-through keeps the tested order, stack and costs. Exact comparison rules out changes to instructions, embedded inputs and placement in the tested media.

## Consequences

A deliberate change to the prefix or replay prologue now needs an explicit check update. The entry contract still depends on prior platform recovery and trusted services. An unavailable CCP remains a separate problem for SUBMIT cancellation and error wording. No new memory, interface, performance, firmware, reader or storage decision follows. The maintenance correction stays separate. Merger and release publication remain on hold.

## Evidence

[Implementation and limits](../../2027-01-01-banked16-prefix.md), [comparison](../../evidence/ccp16-prefix/comparison.json), [reproduction](../../../../tools/audit16/prefix/README.md) and [warm study](../../2027-01-01-banked16-warm.md). Parent 991c5d9a07334ae565a610728d9cd16f787be9c6. The isolated maintenance comparison uses 15025239a52890595104f8063cd0a9e5e1f5dda0. Developer checks do not constitute independent assessment.
