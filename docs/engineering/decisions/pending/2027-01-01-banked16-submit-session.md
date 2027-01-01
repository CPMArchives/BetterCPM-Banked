# Carry the completed SUBMIT operation into session cancellation

Subject: Banked 1.6 default command package prototype
Category: Architecture and recovery
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 1 January 2027. The owner authorized joint prototyping of the reader and service while preserving the architecture constraints. The encoding, placement and failure stops are implementer experiments. No product adoption, maintenance change, merger or publication is authorized.
Related: EDR-0080, EDR-0284, EDR-0699, EDR-0816, EDR-0861, EDR-1103, EDR-1167, EDR-1173

## Context

The [preceding candidate](2027-01-01-banked16-settlement.md) identified two successful queue operations with different obligations. An emulator supplied the distinction and replaced code after refusal. That could not establish whether the real reader, warm path and following program could coexist.

## Decision

In disposable default packages only, publish the actual close or final delete function number after a successful directory result. Keep both values active for source accounting. Consult the existing ECP continuity indication before retiring an unread tail. Use private BDOS and the existing queue FCB for session cancellation. Retain the borrowed user in the attempt marker. Stop on uncertainty, including interrupted restoration. Keep cold cleanup separate.

Copy a service and two messages into retired session startup space at default cold entry. Redirect three operands after copying. Preserve other command packages, the checked machine prefix and ordinary builds. Use independently pinned controls for each development and maintenance comparison.

## Alternatives

A later lookup cannot distinguish a successor. A second active flag duplicates the reader decision. Reusing the abandoned loader precludes a following program. Reserving another bank, expanding common memory or installing a general transaction facility conflicts with the scope or costs more than this experiment requires.

## Reason

The successful operation already identifies the remaining work. A valid close returned directory slot 3 during the first boot. The revised reader accepts 0 through 3 and rejects uncertain status before publishing. A replacement observed through public file operations invalidates the old claim.

## Consequences

Placement ties the experiment to the pinned default package. No live stack, TPA, RSX slot or bank is reserved. Installation and extra calls have unmeasured cost. The watcher is not a file identity mechanism. Nonlocal exit inside the producer, recovery after a stop and trusted handoff without a shell remain open. No independent qualification or safety conclusion follows.

## Evidence

[Prototype and limitations](../../2027-01-01-banked16-submit-session.md) and [reproduction](../../../../tools/audit16/submit/README.md). Parent 32fba3aeedd428297668e48f01ff0ad0e777446c. Separate maintenance comparison 15025239a52890595104f8063cd0a9e5e1f5dda0.
