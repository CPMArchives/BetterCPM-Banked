# Separate device readiness from completion and waiting policy

Subject: Banked RSX 2.0 Q1.3.2 on cpmsim and RomWBW
Category: Architecture
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 2026-12-28, Banked 1.3 development, implementer proposal for discussion

## Context

The binding experiment routes LIST through selector 80h. The Banked integration builder returns zero for that selector in LSTST. A caller polling before output could wait forever. Q1.3.1 protects the provider while an operation is outstanding.

## Decision

Propose Option E. Drivers expose bounded, nonblocking readiness and operation steps. The OS applies operation-specific wait policies outside driver calls. Use an independent monotonic deadline where available and a finite poll budget as a backstop. Distinguish budget exhaustion from elapsed time. Permit deliberate indefinite waits for expected external input with cancellation or recovery. Preserve provider identity and outstanding work after timeout. Do not automatically repeat a possibly accepted write.

## Alternatives

Indefinite polling can strand the caller. A fixed poll count varies with execution speed. Deadlines alone depend on an advancing clock. Caller-only polling burdens legacy applications.

## Reason

Waiting for a character is different from waiting for a controller response. Readiness can change before submission. Expiry alone cannot establish whether the operation took effect.

## Consequences

The OS cannot enforce an outer deadline if a driver never returns. The study must check stalled clocks, readiness transitions, late completion, legacy status and the 512-byte resident MMS limit with 63K TPA and 62K fallback. No timeout values or ABI are approved.

## Evidence

See tools/build_banked_integration.py, study/binding/link.py and study/removal/README.md in Banked PR #98 at 3b4653a996a42781617d34f733dad676cc7e5f5b. The readiness proposal has no emulator qualification yet.
