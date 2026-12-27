# Check conditional flow before ordinary command expansion

Subject: Banked command acquisition, FCP and advanced scripts
Category: Interface feasibility
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026. Banked 1.3 design review. The project owner selected Option A for feasibility testing. The dynamic CPX prerequisite in PR #96 remains in force.
Related: EDR-0050, EDR-0080, EDR-0257, EDR-0322, EDR-0699, EDR-0816, EDR-0975

## Context

An inactive branch must still recognize nesting and its closing clause. In the shared CCP source used by Banked, a drive change can finish before ordinary CPX dispatch. Calling FCP at that point could let B: change drives in a skipped branch. The experimental CPX loader also permits a missing ordinary package to be skipped and lets applications overwrite package data. Either behavior could lose a live condition.

## Decision

The owner selected an early call to a specialized CPX flow package (Option A) before ordinary expansion and dispatch. Implementation awaits dynamic CPX qualification and separate authorization. The following interface, state ownership and recovery details remain implementer proposals for testing.

For study, give the active CCP an early decision on each unexpanded statement from a flow-enabled source. Let a designated CPX flow provider recognize structure and evaluate active predicates. The CCP needs four distinguishable outcomes. Pass an active ordinary statement through unchanged, consume a structural statement, discard an inactive ordinary statement, or abort the affected source on error. Ordinary package lookup cannot provide this guarantee. No byte encoding, reserved command names or new OS service are proposed.

Keep the current SUBMIT and XSUB path as the compatibility control. Share ordinary execution and return handling with a separate advanced source. That source locates statement boundaries, preserves raw text and defers argument substitution until the gate allows it. The provider can request expansion of an active condition alone. A skipped nested opener counts toward depth without evaluating its expression. Its alternate arm remains inactive while any enclosing condition is false. Structural recognition uses literal statement heads in this proposal. Expansion cannot manufacture a closing clause.

Keep the continuation with the shell and source that own it, outside disposable package images. It needs enough information to identify the provider, resume the source, restore nesting and preserve the last relevant result. Suspend a parent during child execution. Reject removal or replacement of a provider in use for the initial trial. If reloading fails, discard the affected continuation and its pending tail, diagnose once and return control to a known caller or clean prompt. Never reinterpret the remainder as unconditional input. Leave unrelated legacy work alone.

## Alternatives

Putting structure in the CCP and predicates in CPX could reduce reloads and simplify recovery, at the cost of fixing grammar in every compatible CCP. Prefer this alternative for comparison if early provider calls are expensive. An interpreter that emits only selected commands simplifies file execution but leaves interactive sequences without the same rules. Ordinary CPX fallback comes too late.

Keeping the two sources separate through acquisition minimizes immediate compatibility risk. A common scheduler with adapters could later share suspension and cleanup, once queue ordering is demonstrated. A single parser risks changing legacy escaping, queue deletion and application input. Replacing SUBMIT or extending the fixed CCP remains outside scope.

## Reason

The CCP controls whether dispatch happens. A package can supply the language without requiring every CCP to understand each predicate. A separate owner for live state lets a maximum-size transient overwrite the package window. The historical ZCPR3 manual, section 1, table 2-3, illustrates the distinction between flow and ordinary commands in a false branch. This proposal makes no claim of ZEX dialect compatibility.

## Consequences

With the feature disabled, retain existing command precedence, raw history, explicit SUBMIT, direct SUB with arguments, counted disk queue and XSUB buffered input. In advanced mode preserve explicit extension and association rules. Never turn a legacy warm return into success or reuse a preceding status. Distinguish a false predicate from an unavailable query, a failed launch, an explicit program result, cancellation and an unknown outcome. Leave dialect, script call versus chaining, mixed-source priority and storage allocation open.

The overlay study measured 121 logical reads for one cold three-package reconstruction. Measure cold, cached and skipped paths separately before choosing a provider call per statement. Compare bounded protected state with optional MMS storage, including the no-MMS case. No capacity is reserved. The smallest tested window left 4,864 bytes after RCP on RomWBW 63K. That figure describes disposable images only.

## Evidence

Banked e18bb1902c243f3b94483d509bf83ce69d16191f, tools/build_banked.py lines 701–729, src/ccp/ccp.mac lines 109–161 and src/banked/ccp.mac show source composition, dispatch order and queue handling. The shell-production report in docs/engineering/evidence/2026-12-26-shell-production/README.md covers bundled and original SUBMIT and a child Function 10 case. It does not qualify a new adapter. PR #96 records the owner direction separately.

Banked 8bb0d030c165ad219d5e7b842501f4ae373ed30f, docs/engineering/evidence/2026-12-27-cpx-shared-overlay/README.md reports preboot CCP replacement, independent unload and reconstruction on laboratory images. Full EDR-0257 coverage, provider lifecycle and an early flow interface remain open.

After dynamic CPX qualification and authorization, trace an inactive branch containing navigation, expansion, alias, explicit transient, association and a nested unavailable query. Expect no ordinary effects or predicate calls. Check duplicate alternate clauses, depth overflow, unfinished input, cancellation, child return and missing providers after a transient. Compare queue retirement, deletion, chaining, warm return, application input and raw history against unchanged Banked and original CP/M controls. Exercise maximum COMs of 64,512 and 63,488 bytes inside active flow on cpmsim and emulated RomWBW with fixed MMS at most 512 bytes. No FCP execution, hardware result or independent assessment is claimed.
