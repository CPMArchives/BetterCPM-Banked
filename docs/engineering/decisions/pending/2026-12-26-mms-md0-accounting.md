# Exclude the protected MD0 directory from public MMS accounting

Subject: BetterCP/M Banked 1.1 Phase D RCZ80_std
Category: Interface and resource reporting
History: Recorded
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Implementation correction applying approved Q10.4 accounting.

## Context

The earlier RC INFO implementation counted 64 protected directory units in both managed capacity and pinned service cost. Its free figure was correct. The sum alone could not detect this error.

## Decision

Report 1,984 managed units and subtract the directory and bitmap from the reserved-unit count when reporting pinned service cost. Preserve physical addressing and allocation bounds. Independently check the five charges and the total against each profile. Remove the stale cpmsim STAT claim of free gateway space.

## Alternatives

Describing the directory as service code inflates managed and pinned bytes. Relocating the allocation origin would disturb established bank calculations without altering available memory.

## Reason

The directory belongs to the firmware disk. Q10 excludes external memory from the pool.

## Consequences

The public RC ledger decreases by 8,192 bytes in two fields. No allocation or resident layout changes.

## Evidence

See the PHASE guest, scaled mapping and ownership tests and the sweep on both targets.

The rebuilt emulator campaign passed all 26 cases. See src/banked/mms/phase-d-results.txt for input hashes and case outcomes and src/banked/mms/README.md for scope and limitations.
