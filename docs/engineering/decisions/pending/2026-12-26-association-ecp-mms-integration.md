# Preserve drive queries when the ECP and MMS share the dispatch path

Subject: BetterCP/M Banked associated scripts, command processing and MMS
Category: Compatibility and integration
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner requested qualification and publication preparation. The study author chose the private layout, injected faults and regression gates.
Related: EDR-0284, EDR-0861, EDR-0961, EDR-0969

## Context

The isolated ECP and staged SUBMIT trials both occupied the same loader gaps. Their separate successes did not prove coexistence. A combined 63K cpmsim image with active MMS failed CONFIG /SET B HOST MMI008. The program reported a missing DISK.FDB even though the catalogue was present. The same operation failed with the ECP study alone and worked in the queue-only control. CONFIG first asks Function 181 for its system drive. The ECP selector inserted five bytes before the drive query, moving its comparison into the MMS installation patch at 13E8h. The 62K control did not install this patch.

## Decision

In the integration trial keep Function 181 at 13E3h and preserve the MMS patch point at 13E8h. Move the extra selector checks to a separate branch. Assert the dispatch layout and exercise CONFIG before and after ECP requests. Limit queue treatment to four explicitly named A0 test handlers. Exercise the opt-in resolver with a fixed script association. Keep the single-queue refusal and staging behavior of the earlier trial.

Reserve ECP and file adapter workspace separately. Restore the queue routine at 1D00h from a checked cold image before installing the CCP. Use a separate disposable image for each failed BIOS WRITE. Exercise retry and abort during creation, record output and publication. Stop the emulator before and after closing a staging record to test restart independently of warm cancellation.

## Alternatives

Keeping the original five-byte insertion breaks system drive discovery. Moving the MMS patch would change both platform installers and recovery. A gap at 0E00h is a disk buffer. The 1718h area belongs to prompt rendering and callback storage. Direct placement at 1D00h lost its contents during cold initialization. A broad filename prefix also captured unrelated programs. Loading from an extra disk file would introduce another failure during startup.

## Reason

The existing fixed contract and native drive query can coexist without additional common memory. The directory and file checks distinguish recovery from a prompt that merely looks healthy. Staging names alone cannot establish ownership after a reset.

## Consequences

The combined experiment added 1,335 bytes to the sum of mapped component sizes, including a 256-byte cold copy and ECP context. Common code and the fixed MMS slot stayed unchanged. A stale stage remains in place and blocks another associated submission. No automatic deletion is authorized. The fixed ECP reply and named handlers are test fixtures. A general CONFIG-managed resolver, simultaneous shell layout, full queue nesting, power-loss durability and real hardware remain outside the demonstrated result.

## Evidence

Banked base 4dec2c0acb425d8dfdd559eef104b952f82d4667. Compare src/banked/mms/install.mac and src/banked/mms/rc/install.mac with src/banked/public-bdos.mac and src/banked/volume-fdb.inc. The queue ownership candidate in PR 39 describes the preceding isolated trial. The integration review kit includes the patch, reproducible guest tests and terminal records. Both 63K profiles use active MMS. The ordinary 62K profiles omit MMS. Fault injection returns a BIOS error before the selected write, without simulating a torn sector.

The corrected cpmsim linear and emulated RomWBW runs completed 40 scenarios across the four profiles. They included 24 single-write injections, eight forced stops and restarts, four CONFIG and handler-selection runs and four combined queue runs. Active directory entries and allocated file blocks present before testing were preserved, and each document disk matched its input. Each control and integrated image reproduced byte for byte on a clean rebuild. This is implementer verification. Independent assessment is pending.
