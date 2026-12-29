# Keep macro playback separate from cooked output lookahead

Subject: Banked keyboard playback lifetime
Category: Console compatibility and recovery
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 27 December 2026, Banked after 1.3, implementer experiment during owner-authorized feasibility study

## Context

The BDOS cooked echo path can read one more byte while emitting output. The trial private BIOS advertised pending macro bytes as required by polling clients. Returning to the CCP after reading one byte could leave the next byte in BDOS even when the filter discarded its own tail.

## Decision

In the revised experiment only, have the output break check defer polling during active playback. Leave ordinary status and direct input available. On warm return and abort clear the filter cursor count and Escape state. Test Ctrl+] as an unconditional disable byte that is returned to the caller. Do not approve this reserved binding or the policy for production.

## Alternatives

Clearing the filter queue alone failed. Clearing all BDOS pending input risks losing physical typeahead. Consuming Ctrl+] then blocking for another key could stall a nonblocking read. Tagging synthetic input throughout BDOS would better distinguish provenance, but requires a wider change and remains open.

## Reason

An unmodified application reading only the first letter of ver through Function 1 produced v, then the next command became ekey. An echo must not transfer a synthetic byte to the next owner. EDR-0785 also requires status to leave input available.

## Consequences

The trial adds a third input-related call-site change and postpones physical break handling during finite playback. A key first noticed by output before any explicit read remains a separate risk. A literal Return inside a macro warrants a command-boundary policy. Recovery while a transfer is in progress still requires a raw path.

## Evidence

See study/kbd/edges.py, probe.mac and the failure and retest transcripts. The two variants use the same 384-byte system-bank budget. No permanent ABI, merge or release was approved.

The first change prevented the echo leak, but a second experiment with WATCH showed an output poll could start a fresh macro. A pending tilde became v at the next prompt. The revised trial replaces the output read at 6176h as well. Mark a new expansion by its nonzero playback pointer high byte and move its first byte back into the private cursor, preserving ordinary BDOS typeahead. This depends on the trial pool address. Prefer explicit origin metadata in any maintained interface. See boundary.py and race.py.

After disabling translation on a managed console, a trial lost the second letter of MONITOR. The device handler may overwrite HL. Preserve the playback pointer around the call even on the disabled path. This uses the last byte of the 5800h region and leaves one byte at 77FFh. Retain the earlier control for comparison.
