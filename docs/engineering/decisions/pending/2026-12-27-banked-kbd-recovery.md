# Separate prompt recovery from application keyboard handling

Subject: BetterCP/M Banked keyboard bypass
Category: Console compatibility
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 December 2026, Banked feasibility discussion, owner accepted the two-level recovery policy

## Context

A broken printable map can prevent typing KBD U. The experimental bypass returns 1Dh to the current consumer. The CCP uses it for cursor right and TED uses it to delete a character. Switching to 1Eh globally would conflict with TED delete line. Swallowing a byte after reporting ready can stall a direct reader.

## Decision

Reserve Ctrl+^ (1Eh) at every interactive CCP prompt as a fixed, protected bypass, before layout or macro lookup, with a separate cold recovery path. Suspend both features, discard the partial command and synthetic tail, clear Escape state and visibly confirm recovery. Preserve unsaved definitions for inspection. Provide a separate user-configurable system-wide bypass, disabled by default. Application input keeps its existing meanings unless the user explicitly opts in. No profile may remove the CCP safeguard.

## Alternatives

A global byte is simple and available inside programs but can collide with editing or transfers. Repeated or timed chords add ambiguity and state. Ctrl+C is already used for cancellation and warm starts. Terminal BREAK needs dependable device support. Profile-specific optional application shortcuts may help experienced users but cannot serve as the only rescue. A dedicated host reset is disruptive.

## Reason

At the prompt the CCP owns the editing buffer and can acknowledge recovery. A serial byte alone cannot identify physical keys or distinguish a paste from typing. No universal application-transparent control byte has been established.

## Consequences

The mandatory level provides recovery at the next interactive prompt. The optional level can act inside applications when the OS receives input. Neither can retract bytes already delivered. A bypass during playback would require physical polling and a typeahead policy. Future automatic startup loading must retain a way to start without the profile. Require separate testing of terminal key generation and the 63K and MMS budgets before deployment.

## Evidence

See src/ccp/ccp.mac at CCP_EDGET, third_party/ted/main.mac at CMDCT and third_party/ted/scrn.mac at DELLN. The study/kbd/bypass.py probe checks delivery on unfiltered guest images. It does not implement recovery.

On both ordinary 63K emulators, injecting 1Eh twice followed by 1Dh yielded 1E 1E 1D. VER worked after 1Eh at an empty prompt. A separate cpmsim trial timed out waiting for 1Ch. The cause was not isolated. These PTY results do not verify a particular terminal key combination.
