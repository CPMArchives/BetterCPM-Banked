# Separate private execution from permanent command bank ownership

Subject: Banked CCP and CPX placement
Category: Feasibility testing
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-28, Banked 1.3.1, investigator test method under the owner-authorized study

## Context

The three logical owners do not describe the full boot configuration. cpmsim also has storage, RAM disk and optional MMS banks. The 63K RomWBW profile maps 16 KiB pages and the firmware application pool has only three banks.

## Decision

Use a disposable guest probe with a temporary high-memory bridge to isolate private execution and lifetime. Test the unmodified control separately under EDR-0257. Require independent evidence of a permanent bridge, exclusive allocation and cold and warm integration before crediting any Bank 0 saving. Extend the first explicit reentry test with a Mini host that recopies the bridge automatically at warm entry. The private image survives while the bank-zero host still occupies its slot. Compare this with EDR-0258 and EDR-0325. No production policy changed.

## Alternatives

Treating high transient addresses as permanent would reduce the TPA. Counting a borrowed storage or firmware bank as spare would risk its live contents. Neither is a deployment option.

## Reason

A full-size COM overwrites the temporary bridge. Reintroducing only that bridge can distinguish preserved private state from successful automatic return.

## Consequences

Automatic return in the modified Mini host tests a specific dispatcher and state buffer. The full default prompt, dynamic loading and availability under allocator pressure remain separate questions. The investigator recommends deferring mandatory or optional deployment pending exclusive reservation and a full service adapter. Use fresh emulators only.

## Evidence

See [the experiment](../../2026-12-28-ccp-placement.md), tools/studies/ccpbank and the 1.3.1 build memory budgets. No independent review has been performed.

The 28 December follow-up in the same report counts the usable portion of the system-top alias once. This corrects an overly restrictive reading of the dedicated-page limit. The investigator proposes testing uniform provider slots and temporary input staging on cpmsim only as a possible follow-up. This proposal preserves seven admissions in the capacity model. The changes have not been implemented, selected or approved. Existing slot addresses, fallback requirements and provider lifetimes remain in force.
