# Repair a borrowed SUBMIT user before stopping on interrupted restoration

Subject: Banked 1.6 default SUBMIT session
Category: Architecture and recovery
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 1 January 2027. The owner authorized a linked prototype with a hard stop on uncertainty. The placement and conditional store are implementer experiments. No merger, publication or risk acceptance is authorized.
Related: EDR-0861

## Context

The session in draft 159 marks restoration before calling Function 32. An interruption before the private setter writes UB_USERNO can strand the stopped guest under user zero. Re-entry after the write needs no additional change.

## Decision

After machine checks, accept the restoration phase C0h through DFh for conditional repair. A zero live user and nonzero saved user permit one private byte store. All restoration-phase paths park with the marker intact. No file operation, outcome publication, BDOS retry or handoff follows. Keep the earlier borrowed-phase rule.

## Alternatives

A repeated BDOS call would traverse a dispatcher that may itself be interrupted. Overwriting an unrelated nonzero user would guess which context is current. An observer-installed routine could test the instructions but would not establish boot-time installation.

## Reason

The pinned setter writes one masked five-bit user number. Under exclusive ownership and intact state the live byte distinguishes a needed repair from one already made. The cold loader clears its FCB extent fields before Open, allowing the first installation stage to reuse them before that clear.

## Consequences

The main service grows by 21 bytes inside the retired Bank 0 startup region. The BCP1 slot size, application memory limits, public ABI and storage format stay fixed. No extra stack frame is needed for the repair. A plausible but corrupted marker can select an incorrect user. The hard stop still prevents command execution. Timing, hardware, replacement processors and independent assurance remain open.

## Evidence

The [linked experiment](../../../../tools/audit16/restore/README.md) contains the linker, layout checks, observer source and boot records. The experiment follows aa36b595. It does not establish recovery from memory corruption.
