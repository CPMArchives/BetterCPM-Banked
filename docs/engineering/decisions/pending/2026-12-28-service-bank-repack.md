# Test a service bank layout with a contiguous command window

Subject: Banked CCP-only feasibility
Category: Memory architecture
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 28 December 2026, Banked 1.3.1, investigator experiment under the owner-authorized CCP-only study

## Context

The 63K RomWBW MMS layout has no 8,704-byte hole. Fixed compact and extended address alternatives consume 7,168 bytes for seven admissions.

## Decision

Test uniform three-page allocations and put the rollback copy below the service stack. Use a disposable build only. Distinguish command-time placement from uninterrupted ownership during admission. Keep the EDR-0257 control and external carriers unchanged.

## Alternatives

A fourth bank violates the study scope. Reserving the input in the released Bank 0 slot would cost 3,712 bytes and require cross-bank access. A shared command and input window needs proven restoration after every change.

## Reason

Testing fixed-slot repacking separately isolates the capacity of the service layout from command execution and return.

## Consequences

Internal addresses and CRC handling require regression testing. No production deployment or reduction of admissions is approved.

## Evidence

See the CCP-only handoff and tools/studies/ccponly. Independent assessment is pending.

The shared input trial failed on six emulator profiles. Even a rejected group replaced the beginning of the staged command image. Keep the input separate. A second experiment moved it to 7400h–827Fh on 63K cpmsim only. The comparison survived, but a relocated cold entry could not safely call the reconstruction worker with services selected. Defer adoption and credit no Bank 0 recovery. This is an investigator recommendation, with no change to the owner's requirements. See [measurements](../../2026-12-28-ccp-only.md).
