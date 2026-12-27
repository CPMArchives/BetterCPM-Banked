# Save and load keyboard profiles with KBD

Subject: BetterCP/M Banked keyboard configuration
Category: User interface and persistence
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026, Banked after 1.3, owner direction for future implementation

## Context

The feasibility prototype switches among built-in presets and shows live assignments. Customizations need a way to survive a cold restart.

## Decision

The owner requested KBD /SAVE and KBD /LOAD. Save the keyboard configuration and restore it on request. File format, filename conventions and argument syntax remain implementation choices. Automatic activation at boot is outside this decision.

## Alternatives

Session-only settings require repeating changes after restart. A single automatically restored setting would not provide explicit save and load operations.

## Reason

Users can reuse a working layout, remaps and macros across sessions.

## Consequences

The implementer recommends storing definitions only, excluding pending keystrokes and internal addresses. Validate a complete profile before replacing live settings. Verify round trips against KBD /SHOW and actual input on both platforms, including a failed load with unsaved changes.

## Evidence

The study at 7fe514974ae4f63e9cdf85fbfb2cc9ba8f303440 demonstrates live configuration only. This follow-up records the requirement. No persistence code or tests are included.
