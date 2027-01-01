# Retire live reader switching and drop full CCP replacement from Banked design goals

Subject: BetterCP/M Banked 1.6 command processing and session recovery
Category: Architecture
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 1 January 2027, Banked 1.6, owner confirmation of the earlier direction, recorded by the Coordinator
Related: EDR-1133, EDR-1134, EDR-1157, EDR-1167, EDR-1175

## Context

Banked 1.5 exposed a trusted command reader switch while retaining a resident host. Replacing the whole CCP through a separately installed alternative is a different capability. The architecture studies used the absence of the original shell to expose dependencies in execution and recovery.

## Decision

The owner confirmed retirement of live reader selection, including CCP MINI and CCP DEFAULT, and dropped support for installing an entirely different CCP as a product objective. This supersedes the replacement objective of EDR-1133 and EDR-1134 for future Banked work and ends the EDR-1157 experiment as a product direction. Keep historical results and any checks still needed to protect supported boot and recovery paths. Retain nested shells and CPX extensibility. Keep the session ownership and recovery findings. The 1.6 review no longer needs to demonstrate a second command processor.

## Alternatives

Retain both mechanisms, or retire only live switching while designing an offline replacement interface. Neither option had an identified benefit sufficient to justify the additional architecture for Banked.

## Reason

The owner found that much of the desired behavior can be delivered through existing facilities and extensions. A session still has to settle an interrupted command safely even with a single CCP.

## Consequences

Inventory existing commands, reader interfaces, discovery callers and documentation before proposing a bounded retirement change. Preserve execution, recovery, nested shell and CPX behavior. Distinguish recovery of the supported CCP from installing a different interpreter. No specific removal patch, memory reuse, fallback policy or new runtime is approved. Released 1.5.2 remains unchanged. No performance or capacity gain is assumed.

## Evidence

[Released reader scope](https://github.com/CPMArchives/BetterCPM-Banked/blob/banked-v1.5/docs/releases/BANKED-1.5.md), [reader study](https://github.com/CPMArchives/BetterCPM-Banked/pull/139), [earlier removal proposal](https://github.com/CPMArchives/BetterCPM-Banked/pull/140), [system-wide review](https://github.com/CPMArchives/BetterCPM-Banked/pull/146) and [consolidated studies](https://github.com/CPMArchives/BetterCPM-Banked/pull/141). The owner confirmed both scope decisions on 1 January 2027. Compatibility effects and the implementation still require review.
