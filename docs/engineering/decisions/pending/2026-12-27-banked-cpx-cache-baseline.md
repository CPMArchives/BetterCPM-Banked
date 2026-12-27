# Use cached CPX reconstruction as the development baseline

Subject: BetterCP/M Banked replaceable CCP and dynamic CPX
Category: Command processing and memory placement
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 27 December 2026. The owner accepted the development direction following the shared overlay study. Production qualification remains open.
Related: EDR-0014, EDR-0050, EDR-0257, EDR-0258, EDR-0325, EDR-0334, EDR-0436

## Context

A replaceable CCP needs to support several independently managed packages while a transient can overwrite the entire TPA. Ordinary stock RomWBW has no spare application bank with MD0 intact.

## Decision

Use cached reconstruction as the baseline for further development. Preserve the active selection outside the TPA. Reuse package images while the command processor retains valid contents. Reconstruct them on demand after transient use or other invalidation. Retain 63K TPA, the 62K fallback and the 512-byte fixed MMS ceiling on both platforms. Require neither a dedicated bank nor active MMS.

## Alternatives

Reconstructing on every dispatch gives the same measured capacity but repeats disk reads. The dedicated bank studied under EDR-0258 remains a possible optional enhancement. Its extra physical memory requirement rules it out as the baseline.

## Reason

In the three-package trial, each cache hit avoided 121 logical record reads. Both policies supported multiple packages and the maximum transient on both emulators.

## Consequences

The prototype's eight entries and fixed addresses are experimental. Package selection can survive reconstruction while mutable state inside a discarded image is lost. State ownership, source identity, cache invalidation, lifecycle callbacks and media recovery still require design and qualification. This decision does not approve release or live CCP swapping.

## Evidence

Banked PR #85, study commit 8bb0d030c165ad219d5e7b842501f4ae373ed30f, documents 24 emulator cases and their limits. The earlier experiment record captures the recommendation before owner acceptance. PRs #82 and #84 cover placement and the dedicated-bank alternative.
