# Preserve exclusive MMS ownership and support shell-mediated exchange

Subject: BetterCP/M Banked Q7.5, both MMS platforms
Category: Interapplication communication
History: Accepted
Implementation: Not established
Assessment: Unassessed
Record: 25 December 2026. The owner approved the Q7.5 direction including investigation of the higher-level services. No public ABI, packaging or RSX placement was selected.

## Context

The Q7.1–Q7.4 owner lifetime policy reclaims a departing invocation's objects. A recipient of a command result may have no active owner when its producer exits. EDR-0250 provides common allocation services.

## Decision

Retain one owner per allocation. Permit authorized transfer to a live recipient, ending the former owner's access on success. Keep cleanup owner-specific. Defer general shared writable memory. Use shell-mediated exchange as the design direction for arguments, selected files, results, pipelines and explicitly retained state. Investigate a separate optional exchange facility for named data, repeated reads, clipboard and exclusive consumption. Consider an RSX without committing to one.

## Alternatives

Files remain useful for existing software. Copies can double payload storage. General grants and shared ownership add revocation and cleanup complexity. A permanent directory in MMS would consume core resources.

## Reason

A surviving owner can bridge sequential commands without simultaneous execution. Repeated retrieval and single-recipient transfer serve different purposes. Keeping publication policy above MMS preserves its ownership model.

## Consequences

Define scoping, format, discovery, failed launch, cleanup and publication rules separately. Read-only consumers cannot rely on writable mappings for enforcement. Q7.6 through Q7.8 remain open.

## Evidence

See 2026-12-25-mms-q7-exchange and 2026-12-25-mms-q7-lifetime-approval. The isolated services demonstrate private TRANSFER and explicit FREEALL. Production authorization and shell exchange are unqualified.
