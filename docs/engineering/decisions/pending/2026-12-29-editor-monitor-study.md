# Relocate editing and monitor logic while retaining existing service boundaries

Subject: Banked command processor
Category: Memory architecture
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 29 December 2026, Banked, continuation of the owner-authorized CCP integration investigation

## Context

PR 119 demonstrated a 320-byte allocation but transferred two complete PDS windows in both directions per ordinary command. The remaining editor and monitor have binding fixups and application-bank dependencies.

## Decision

Test the editor state machine and monitor dispatch including PEEK and POKE in Bank 2. Keep command acquisition, history binding, device I/O, application reads and writes, and CPX retirement under their existing owners. Preserve the patched history operand locations. Measure each reclaimed span using alternating contents. After observing longer typing times, test a separate append-only path for printable characters at the live end of the line. Retain the full path for control and in-line edits. Compare both with the release, matched control and PR 119 using accepted-key to next-poll T-states. Avoid changing the public interface.

## Alternatives

A full immediate move risks invalidating patched operands. A fourth bank would increase the hardware requirement. Leaving the split unchanged offers little room for growth.

## Reason

The proposed boundaries permit command-level comparisons and independent review of the application memory calls implicated in the previous monitor incident.

## Consequences

More transitions during editing may offset savings on dispatch. The experimental stack and interrupt assumptions require qualification. Keep production unchanged and preserve the resident MMS ceiling, TPA and fallback on both platforms.

## Evidence

The baseline is docs/engineering/2026-12-29-split-ccp.md. See docs/engineering/2026-12-29-editor-monitor.md and docs/engineering/evidence/editor-monitor.json. The rotating test covers 1,384 bytes in five spans. The optional append path reduced the extra typing cost for a 31-character line on plain cpmsim from approximately 4.5% to 1.5% versus 1.3.1. The host PTY needed extended input processing disabled for Ctrl-V on RomWBW. Measurements are implementation evidence only.
