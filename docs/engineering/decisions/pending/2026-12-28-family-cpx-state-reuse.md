# Reuse RSX validation and publication rules in the CPX continuity study

Subject: Standard and Banked CPX state lifetime
Category: Command processing
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 28 December 2026. The owner requested a reuse investigation before interface design. The owner subsequently authorized joint feasibility tests. The interface and lifetime policy remain proposals.
Related: EDR-0325, EDR-0334, EDR-0996

## Context

Standard 1.4.1 reconstructs CPXs after transient handoff. Banked retains the requested names and retires a cached chain. Neither promises preservation of arbitrary live CPX bytes. The Standard STATEFUL class moves an existing allocation without normal shutdown or initialization. STATE_PRESERVING reserves a future contract.

## Decision

Propose carrying forward the existing separation of membership and instance lifetime. Evaluate the Banked RSX state-copy discipline for small pointer-free values and the Standard staged transaction rules for failed operations. Keep a resident service as a comparison for data needed during the transient. No format, function number, storage reservation or package limit is selected.

A test fixture deliberately kept the stored value after unloading. Production must distinguish a new instance from reconstruction of the previous one.

## Alternatives

An opaque full-image move needs a second home throughout execution, a complete map of runtime pointers, lifecycle changes and address-space support. A resident RSX per CPX adds installation costs. Existing stateless behavior remains suitable for packages that can reconstruct every value.

## Reason

A test CPX lost a counter on all six Banked boots while a companion RSX retained its own counter. In the isolated Standard mover trial, copying the bytes without runtime pointer metadata left a stale address. Initialization after movement erased the counter. These are distinct problems.

## Consequences

Preserve ordinary legacy shutdown and initialization. Prefer an opt-in, pointer-free value owned by a package instance in a shell. Preserve it across transient handoff, monitor retirement and duplicate load. Retire it only on successful removal, incompatible replacement, shell destruction or cold start. No opaque snapshot or published raw address. Test rollback, changed package identity, unload followed by reload, nested sessions and monitor retirement. Preserve the Banked 512-byte MMS ceiling and both TPA boundaries. No new resource is reserved.

## Evidence

See docs/engineering/2026-12-28-cpx-state-lifetime.md. Both Standard profiles reached the resident test service. The Banked local resolver handles only S0. A separate private counter survived six maximum COM handoffs and retained stale data after explicit removal in all six. For central review under EDR-0861. No production changes or independent qualification.
