# Bind history through a descriptor and move redraw into Bank 2

Subject: Banked command processor
Category: Memory architecture
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 29 December 2026, continuation of the authorized Banked relocation study

## Context

The previous prototype left history fixups interleaved with recovered editor space. Redraw and history calls take place inside a suspended cross-bank service.

## Decision

Test a short list of existing binder fixups for the history address, capacity and remaining work bytes. Use a Bank 2 scratch copy during history operations and a separate callback stack slot during redraw. Retain the existing application-memory and console services. Include the append optimization in this trial.

## Alternatives

Retaining all old operands would leave small unusable fragments. Permanent duplicate history would need a consistency protocol across warm boots and shell changes. Per-character cross-bank output would add unnecessary transitions.

## Reason

Binding the location once keeps the existing persistent directory authoritative while permitting larger consecutive allocations.

## Consequences

Measure command latency, especially on Enter. Check disabled history, recall, eviction and simultaneous variable storage. Keep production unchanged pending further qualification.

## Evidence

See docs/engineering/2026-12-29-editor-monitor.md for the comparison baseline. Independent review remains open.

## Follow-up experiment

On 29 December the implementer chose to compare a narrower copy with the full window after measuring about 110,000 additional T-states on Enter. Limit the initial history validation to the six bytes the routine reads or initializes. Copy the variable owner and directory on import and only the variable owner on export. Keep the full window build for comparison. This is a performance experiment, with no production default change.

Banked directly sets 192 history bytes at cold composition. Changing BCST cannot select a different history size. Altering the core on disk was rejected by recovery. A cpmsim-only test hook varies the initial constants in RAM before composition while retaining the real binder and unchanged disk. The extra sizes provide test coverage only.

## Console qualification

The RC2014 console returned the older command on a Ctrl-J test on both PR 121 and the new build. The implementer separated the byte-delivery test from recall and live-line restoration. Keep Ctrl-J in the cpmsim tests, use Ctrl-X for independent line discard on RomWBW, and retain the failed navigation result as a limitation. Do not remap the guest keyboard on the basis of emulator behavior.

The [study report](../../2026-12-29-history-display.md) records the space and timing trade-offs. The next step requires independent assessment before any deployment decision.
