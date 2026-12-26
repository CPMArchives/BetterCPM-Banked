# Compare legacy working directories and isolate DRI queue placement

Subject: Banked file association launch context
Category: Experimental compatibility
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner authorized isolated B and C comparison with original DRI SUBMIT. The study author chose fixtures and a queue-routing experiment. No production hook approved.

## Context

A4 launches an A0 handler for a B7 file. Selecting user 7 exposes the file but redirects relative work. The Banked CCP consumes the submit stream through CS_A0CALL in user zero.

## Decision

Compare B, A7 with a B-qualified filename, to C, B7 with a local filename. Restore full caller drive and user at warm entry before processing the queue. For the DRI experiment only, compare unchanged queue handling with selection of user zero around A:$$$.SUB FCB operations by the fixture processor. Keep the DRI binary unchanged. Recommend C for document-relative output and B when the handler needs the caller drive and understands drive prefixes. Keep script policy separate.

## Alternatives

Restoring only after SUBMIT returns leaves a valid stream in A7 that the CCP misses. A user-specific queue reader would need to remember and validate stream ownership. Using the bundled utility for associations could avoid a compatibility adapter but would not demonstrate original SUBMIT. A general file translation mechanism has broader compatibility costs.

## Reason

Read the intended file and verify side effects separately from returning to the expected prompt. Isolate the source user, stream location and execution user. Preserve EDR-0699 and keep the access requirements in EDR-0367 and EDR-0370.

## Consequences

The plain hook increased linked banked size by 112 bytes. With the special-case queue trial the total increase was 212 bytes. The trial temporarily occupies 4991h and 4B80h, overlapping ECP proposals. The 512-byte fixed MMS slot and common components remained byte-identical to controls. Neither the handler-name fixture nor its temporary queue switch is suitable for deployment. Resolve authorization, pending queue collisions, interrupted writes, lost drives and combined placement before integration.

## Evidence

Banked 4dec2c0acb425d8dfdd559eef104b952f82d4667, Z80/8080 Macro Assembler 2.1, cpmsim and stock RomWBW 3.6.0 in RC2014 emulation. Each profile selected the B7 marker over same-name decoys. Relative output appeared in A7 for B and B7 for C. Normal return, warm return, absent input and Ctrl-C restored A4. Both policies restored A20 after a guest changed user from 7 to 3 and after a DRI missing-script error.

The original DRI program matching SHA-256 58c1bffcd07a52e37939de20ce4799be92018a28846351928f4631ecebd27a5c left a reverse-counted A7 queue in the plain trial. With the adapter both launches read the B7 script and the queued program observed A4. Both disks were clear of submit streams afterwards. Across both builds 24 direct and policy-selected maximum COM executions passed. Each 63 KiB image retained active MMS with 512 bytes on cpmsim and 506 plus six padding bytes on RomWBW. Both ordinary 62 KiB fallback images ran without MMS. No actual WordStar or MBASIC or physical board was tested.
