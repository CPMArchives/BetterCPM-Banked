# Protect unread SUBMIT commands during associated launches

Subject: Banked CCP and legacy script handlers
Category: Compatibility and recovery
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026, BetterCP/M Banked. Implementer trial under owner direction to qualify per-handler launch context on both platforms.
Related: EDR-0284, EDR-0961, EDR-0969

## Context

The CCP consumes A0:$$$.SUB. Directing an associated writer there solves visibility across user areas but allows it to replace unread commands. An A4 parent submitted an A7 child using either original DRI SUBMIT or the bundled utility. With direct routing the child ran and the final parent marker disappeared in all eight cases.

## Decision

Qualify a single queue with staged publication for associated scripts. Refuse the child with QUEUE BUSY if the live or staging name already exists. Let the parent continue. Permit a last-command handoff once the CCP retires the parent queue. This is an experimental compatibility policy. The owner has not selected full script nesting or approved release behavior.

Redirect only the trial handler's explicit A:$$$.SUB operations to A0:$$Q.SUB. Track creation, sequential write failure and close. On warm return discard owned staging on Ctrl-C, incomplete close or observed write failure. Otherwise recheck the live name before renaming, then restore the caller before command processing. The write failure check was added because a writer can close successfully after a failed write.

## Alternatives

Direct replacement loses work. Bundled SUBMIT alone exhibited the same loss. Saving and resuming a stack of queues would support nested calls but requires separate rules for XSUB input, cancellation, depth and recovery. Defer that feature. Never remove a pre-existing staging file solely by name.

## Reason

The CCP can keep consuming its existing queue format. A writer can prepare a new stream without exposing a partial command to the CCP. A visible refusal preserves the parent while allowing a final handoff.

## Consequences

A mid-script child does not execute. A parent that assumes success may continue without the child's output. A stale file blocks new submissions. The fixture adds 483 linked bytes in the system bank including fault instrumentation. Its temporary addresses overlap other experiments. The common component and 512-byte MMS slot were unchanged. Concurrent writers, handler identification, media loss, failed probes or deletion, interrupted rename, repeated tail calls and combined placement with ECP remain unqualified. This does not establish crash safety.

## Evidence

Banked base 4dec2c0acb425d8dfdd559eef104b952f82d4667 and the launch experiment in PR 39. Isolated cpmsim and emulated RomWBW runs used active 63K MMS and ordinary 62K fallback on each. The original DRI binary matched SHA-256 58c1bffcd07a52e37939de20ce4799be92018a28846351928f4631ecebd27a5c. All eight guarded collisions preserved the parent. Each profile also passed a DRI tail handoff, standalone launches, two XSUB answers, a missing script, caller restoration and a full-size COM launch. A cooperating writer received Ctrl-C before and after close and a separate injected second-write error followed by successful close. Each retry worked. Raw A disk checks found no live queue and preserved an unrelated staging record byte for byte. These fault cases used a test writer. No hardware or physical disk fault was exercised.
