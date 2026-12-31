# Retire live command-reader selection in Banked 1.5.1

Subject: Banked 1.5.1 maintenance interface
Category: Interface
History: Accepted
Implementation: Implemented
Assessment: Unassessed
Record: 31 December 2026, owner authorized implementation and developer regression for independent review. Merger and publication remain on hold.

## Context

EDR-1155 targeted replaceable command processors. EDR-1157 recorded a trial that retained the same host and changed line acquisition only. The 1.5 distribution supported that reader, including arbitrary trusted names. PR 139 demonstrated that removing it preserves the built-in reader and CPX lifecycle. That proposal and this implementation represent one retirement decision for central consolidation.

## Decision

Withdraw the CCP name selector, both live and staging records, its installer and the distributed MINI.CCP example. Keep a private negative test fixture. Route input directly to the built-in reader. Preserve ordinary command resolution, both stacks, dispatch checkpoints, CPX state, seven RSX admissions and the separate offline BCP1 tools of EDR-1134. Assign the two returned Bank 0 ranges to the existing B2STAT memory check until explicitly reassigned.

## Alternatives

Hiding the interface in documentation or dropping only the example would still allow arbitrary A0 reader packages and save no resident bytes. Delaying to the architecture study would prolong support for an interface with no established deployment need.

## Reason

The interface duplicates ordinary command extension for the supplied example. It does not demonstrate independent command interpretation. The isolated retirement study recovered 764 Bank 0 bytes in two spans without a new bank or TPA reduction.

## Consequences

Scripts selecting readers need migration. Use ECHO for the former MINI example. Normal resolution may find a separately installed CCP or SHOW command. The Bank 2 loop shrinks by ten bytes. Rebuild and distribute matching host and backup segments. The prior 1.5 release and its evidence remain historical. This maintenance decision does not select a 1.6 design or revoke unrelated environment requirements.

## Evidence

[Study and earlier proposal](https://github.com/CPMArchives/BetterCPM-Banked/pull/139), [implementation and qualification instructions](../../2026-12-31-ccp151-assurance.md) and [migration notes](../../../releases/BANKED-1.5.1.md).
