# Separate Model 4 selector evidence from operating system fit

Subject: Banked Model 4
Category: Platform investigation
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 27 December 2026 · Banked e18bb190 · implementer experiment within the owner’s Model 4 study

## Context

The cpmsim profile reserves three private 36 KiB views. Stock Model 4 selectors can instead expose three 32 KiB lower windows with one fixed upper half. Enabling keyboard and video also hides the top of RAM.

## Decision

Test a fixed upper half with a relocated selector probe, then execute console operations from low RAM with a low stack. Use a deliberate duplicate selector to check the detector. Treat the HyperMEM extension register as a hypothesis. Keep the existing MMS accounting rule and require separate runtime evidence for each profile.

## Alternatives

Direct reuse of the cpmsim map exceeds stock capacity. The RomWBW transition assumes independent page registers. Shrinking the TPA cannot by itself keep instructions visible under the display aperture. Defer a production adapter until the guest tests run.

## Reason

A disposable boot sector test can distinguish window aliasing from linker or operating system failures. Keeping the display transition below the aperture avoids fetching the return path from video memory.

## Consequences

The probe discards bootstrap state and cannot certify the application gateway, interrupts, disk services or free memory. No change to supported machines or release policy.

## Evidence

See tests/model4-map and the Model 4 study report. Scope was submitted separately in PR #99. Host service denial leaves native execution unverified.

The experimental fixed kernel changes the copy port and home and metadata selectors. Masking the unit index at 127 to bound runs to 32 KiB first yielded 514 bytes. Remove two ALLOC padding bytes for this experiment only. This keeps DISCOVER at 57D7h and LIMIT at 57F0h. An unmasked 64 KiB run risks crossing the window. Verify all internal references before installation. The extracted mover alone was exercised in the fixture.
