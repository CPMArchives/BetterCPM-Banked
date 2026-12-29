# Protect declared terminal input sequences during keyboard translation

Subject: Banked keyboard and serial input
Category: Console compatibility
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026, implementer proposal in feasibility discussion, pending owner judgment

## Context

Serial Escape can be a complete key, a prefix or the start of an application command. An unqualified bypass of the next character makes a Dvorak j remain j after standalone Escape. The current MONITOR setting describes application output. It cannot establish what the keyboard sends.

## Decision

Propose returning Escape immediately. In an explicitly selected keyboard input profile, protect recognized prefixes and sequence bytes from layout conversion and macro lookup as they arrive. For ordinary input outside a declared prefix, resume normal processing on that same byte. Keep complete unknown CSI key codes literal. Bound malformed input, reset on cancellation and change of input owner, and let the selected recovery mechanism take precedence. Preserve status and polling semantics under EDR-0785. Leave key interpretation to the application or CCP. No profile default or length limit has been approved.

## Alternatives

Translating every printable byte corrupts terminal codes. Protecting the next byte unconditionally misclassifies ordinary typing. An inter-byte timeout depends on the transport, clock and reader scheduling. Complete-key buffering can support bindings on multi-byte keys but complicates standalone Escape and nonblocking reads. An explicit transparent mode avoids all transformation at the cost of disabling the keyboard features.

## Reason

A streaming recognizer can preserve slow recognized sequences without delaying Escape or fetching speculative input. Distinct input profiles can limit ambiguous prefixes. The same byte stream can still represent two intentions, including Alt chords and literal typing.

## Consequences

Declared sequences win exact collisions. Partial prefixes, unsupported protocols and input that crosses application modes remain risks. A strict length bound and recovery policy need tests. Measure placement against both TPA profiles and the existing MMS limit. No estimate of fit is a qualification result.

## Evidence

See study/kbd/filter.mac, cases.py and evidence/cpmsim-63-guard.txt and romwbw-63-guard.txt. Both probes passed delayed ESC [ A, ESC O B and ESC [ 99 ~ intact, but ESC j j returned 1B 6A 68. These are results for the original heuristic only. Compare third_party/ted/main.mac at XLTESC, sdk/banked/tcap/demo.mac and docs/user/TCAP-BANKED.md.
