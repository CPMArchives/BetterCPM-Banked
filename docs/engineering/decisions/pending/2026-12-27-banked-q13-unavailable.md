# Protect live device routes and handle unavailable devices explicitly

Subject: Banked RSX 2.0 Q1.3 on cpmsim and RomWBW
Category: Architecture and feasibility
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 2026-12-27, Banked 1.3 development, conditional owner direction for Q1.3 Option E, Q1.3.1 under discussion

## Context

The Q1.2 experiment allowed removal of a controller while LIST still selected it. Subsequent output could disappear. EDR-0016 and EDR-0560 inform the distinction between predictable routing and saved preferences. Retain the 512-byte resident MMS limit, 63K TPA and 62K fallback.

## Decision

Conditionally adopt Option E for Q1.3. Prevent planned removal from breaking live dependencies. Handle unexpected loss separately with explicit native errors and legacy recovery through an independent console path. Avoid silent discard and arbitrary substitution. An explicit NUL assignment remains legitimate. Distinguish temporary delay from uncertain completion before retrying.

The Q1.3.1 proposal would protect standing routes through aliases, actual claims, outstanding operations and existing RSX dependencies across all units of the provider. A saved preference or dormant name alone would not prevent removal. A temporary IOBYTE change would not release a standing assignment. These details await a decision.

## Alternatives

Silent discard hides loss. Automatic substitution can misdirect data. Interactive recovery alone fails unattended callers. Removal checks alone cannot address runtime failure. For Q1.3.1, counting every stored reference obstructs maintenance, while counting only calls, routes or explicit opens misses other users.

## Reason

A legacy application can pause between LIST calls without closing a stream. An idle RSX can therefore still be needed. Conversely a stored startup preference may refer to hardware absent for the entire session.

## Consequences

The proposal needs a reliable distinction between standing assignments and transient selectors, safe driver shutdown and diagnostics identifying blockers. Readiness limits, legacy and unattended recovery, emergency console availability and native error details remain open. No resident space increase is authorized.

## Evidence

See Banked PR #98 at 9c7a6e3f14508255b85aeaaf449a9c622f0a821f, study/binding/README.md and study/binding/printer.mac for the synthetic binding trial. See IDLE and REMOVE in src/banked/rsx-leaf.mac and UB_LIST in src/bdos/unified.mac. Q1.3 behavior and memory fit have yet to be tested on either emulator.
