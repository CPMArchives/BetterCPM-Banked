# Separate machine recovery from session resumption

Subject: Banked 1.6 execution and return architecture
Category: Architecture and lifecycle
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 31 December 2026. The project owner commissioned autonomous execution-and-return architecture study, preserving all architectural constraints and keeping the 1.5.1 correction separate. The contracts and migration below are implementer recommendations for review, not approval of production implementation or residual risk.
Related: EDR-0278, EDR-0432, EDR-0861, EDR-0881, EDR-1103, EDR-1108, EDR-1167

## Context

The same console assembly unit contains public application services, startup, warm return, execution integrity and shell error selection. Existing gateway, association, ECP, shell, CPX and MMS records have distinct meanings and lifetimes. Returning from an overlay entry does not end every obligation to that overlay. A composed source path also differs from historical prototype source, and installed MMS warm hooks differ by platform.

## Decision

Propose one ordered machine-return path using named internal calls, with mapping/stack safety and validated resident services established before session resumption. Each service retains authority over its own state. Session services retain pending work; the CCP interprets commands and renders ordinary errors; execution owns selected-file loading and its existing independent checks. Preserve exit-specific batch semantics and the IOBYTE rule. Treat the study state diagram as obligations, not a new runtime state machine or scheduler.

Begin migration by separating source ownership at stable public addresses, reconciling the separately qualified 1.5.1 control before implementation comparison. No allocation, new selector, ABI, bank move, reader retirement or combination of earlier experiments is selected. Any added progress field needs a demonstrated case and measured fit. Keep the three-bank reference, 63/62 KiB profiles, seven admissions, 512-byte fixed MMS ceiling, existing storage/firmware ownership and supported command features.

## Alternatives

A universal continuation packet would conflate call context, session work and package rollback. A message bus or cleanup registry would add dispatch, registration and failure machinery to existing direct paths. A fourth mandatory bank would relax hardware requirements before ownership is settled. A general journal would create media-format and recovery obligations beyond this task. Blindly replaying a filesystem effect cannot establish exactly-once publication. Moving all console code together would preserve mixed responsibilities. A file split with unchanged private cross-owner imports would be insufficient.

## Reason

Recovery knows when it is safe to resume; the session knows what may resume. Existing owner records already represent most of the needed distinctions. Make their ordering and failure obligations explicit rather than creating another layer of mutable state. Distinguish at-most-once command consumption from uncertain filesystem outcomes; reconcile the latter or refuse resumption. Do not claim power-loss atomicity.

## Consequences

The first experiment may recover no bytes. It must demonstrate removed dependencies, stable application contracts and inspectable warm ordering. Future qualification must cover both platforms, all profile combinations, installed MMS hooks, all termination forms, interrupted owner operations, nested shells, ECP, CPX callback aborts, service/device recovery, full application extents, seven admissions and forced fallback. Source observations are not runtime qualification. The maintenance correction, production merger, publication and independent assessment remain separate.

## Evidence

[Architecture, source observations, constraints and migration gates](../../2026-12-31-banked16-execution-return.md), [Phase C inventory](../../2026-12-31-banked16-kernel-boundary.md) and [reproduction](../../../../tools/audit16/execution/README.md). Released source reference is 6398a999e5fade09dd5a44f167126935dc84f333; Phase C base is 90c1d1b857417790bfaaf1d4990ba46bed63d595. No product instructions or allocations are changed and no new emulator qualification is asserted.
