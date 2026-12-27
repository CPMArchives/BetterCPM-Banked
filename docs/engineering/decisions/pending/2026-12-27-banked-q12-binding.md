# Evaluate OS-controlled binding and optional logical device names

Subject: Banked RSX 2.0 Q1.2 on cpmsim and RomWBW
Category: Architecture and feasibility
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-27, Banked 1.3 development, owner conditionally accepted D with E as a complementary enhancement for isolated testing

## Context

Q1.1 controls registration. Binding determines which registered unit receives a request. EDR-0016 requires predictable assignments. EDR-0560 separates saved and live state and EDR-1103 covers direct warm returns after IOBYTE changes. Keep the 512-byte resident MMS ceiling, 63K TPA and 62K fallback.

## Decision

The owner conditionally selected OS-controlled defaults with explicit overrides and optional named bindings. The implementer tested opt-in clock selection on a unique match, refusal to substitute for a missing explicit clock, explicit-only LIST routing and a two-entry device name table. The console is outside automatic selection. Trial selector values, resource identities, name lengths and management operations are private choices. No final policy for missing output devices is approved.

## Alternatives

Automatic assignment and accepting the first driver suggestion make results depend on load order. Explicit-only binding is simpler but requires manual intervention even for a single eligible clock. Names add indirection and storage and remain optional. A dynamic cache could reduce dispatch cost but would require invalidation on every change.

## Reason

Testing both provider orders distinguishes unique selection from first-match selection. A missing preferred provider and a returning controller with fewer channels distinguish a retained preference from a valid route. Reassigning a name lets an unchanged caller reach a different channel.

## Consequences

The experiment scans the live registry per request. The initial four-row registration table overlapped TCAP name checks by eight bytes. Removing unused instrumentation and moving the registration block restored the checks. Suppressing output to an unavailable route prevents misdirection but loses bytes. Production work needs explicit missing-device behavior, status, ownership, capacity and latency decisions. Startup command replay does not qualify a CONFIG editor or atomic persistence.

## Evidence

See study/binding/README.md and the emulator command logs in PR #98. The tests use synthetic drivers, the Q1.1 admission path, the actual BDOS and BIOS LIST paths and disposable media. Full terminal integration, physical hardware and independent assessment remain outstanding.
