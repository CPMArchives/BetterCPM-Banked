# Include Model 4 operating systems in comparative research

Subject: BetterCP/M Banked historical comparisons
Category: Engineering research
History: Accepted
Implementation: Not applicable
Assessment: Unassessed
Record: 2026-12-27, Banked, owner-approved research scope only

## Context

Z-System provides a command environment comparison. Model 4 systems also offer documented examples of allocating banked memory among resident utilities and switching between applications.

## Decision

Study TRSDOS 6 and LS-DOS 6.3 alongside Z-System. The owner expressed interest in DoubleDuty. Examine that utility separately from operating system facilities. Preserve EDR-0100 and EDR-0101. No implementation, compatibility target or release change follows from this comparison.

## Alternatives

Restricting research to Z-System would omit the Model 4 examples. Adopting a particular partition layout or switching mechanism is premature without measurements on Banked.

## Reason

The period record distinguishes what a user could resume from what remained shared. It gives concrete cases for examining memory contention and display restoration.

## Consequences

Distinguish stock behavior from patches and add-ons. Compare resident cost, resource ownership and restoration against the current Banked study. Do not infer that a 128 KiB demonstration provides two 63 KiB application areas or that an inactive program runs in the background.

## Evidence

The MISOSYS Quarterly, Fall 1986, page 33, The BANKER, https://tim-mann.org/trs80/doc/TMQ%20Vol%20I.ii.pdf and Spring 1990, pages 7, 8 and 50, https://www.tim-mann.org/trs80/doc/TMQ%20Vol%20IV.iii.pdf describe allocation, application switching, graphics limitations and PRO-WAM. See docs/engineering/BetterCPM-Banked-Task-Switching-Handoff.txt for the earlier Banked question. Direct execution of DoubleDuty remains unverified.
