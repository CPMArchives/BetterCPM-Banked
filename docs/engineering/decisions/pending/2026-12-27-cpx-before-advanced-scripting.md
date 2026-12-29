# Defer advanced scripting until dynamic CPX and share the execution framework

Subject: Banked command-processing extensions and automation
Category: Requirements and direction
History: Accepted
Implementation: Unimplemented
Assessment: Unassessed
Record: 27 Dec 2026; BetterCP/M Banked 1.x; project-owner agreement on dependency and subsequent framework direction

## Context

Banked 1.3 has ECP, configured script and document associations, nesting support and a fixed CCP. The current roadmap still identifies dynamic CPX 2.0 and advanced conditional command execution as unfinished. Z-System separates loadable flow-control commands from the primary command processor and ZEX is an advanced memory-based command-file processor. EDR-0322 separates CPX command extensions from RSX system extensions; EDR-0279 stages environment integration ahead of scripting. EDR-0975 accepts direct SUB and ZEX invocation without sacrificing existing explicit SUBMIT behavior.

## Decision

The owner agreed that CPX is a natural place for advanced command processing and directed waiting until the currently unfinished dynamic CPX machinery is functional. Treat FCP-style flow control and ZEX-style script processing as a coordinated command-environment investigation to resume after a working dynamic CPX foundation, not a new core operating-system subsystem. The exact division between CCP dispatcher, special CPX flow-control role, script interpreter and shared session/MMS storage is still a proposal. In particular, ordinary CPX dispatch alone will not establish conditional execution unless the active CCP has a defined way to recognize structural commands and suppress other commands in inactive branches. Retain full advertised 63 and 62 KiB TPA and existing CP/M behavior. The owner subsequently concurred with investigating a common command-execution framework for advanced scripts and legacy SUBMIT, with distinct compatibility modes, and requested a handoff to a dedicated FCP thread. Share command dispatch, execution accounting, parameter-handling machinery and session services where compatible; retain original SUBMIT/XSUB behavior and disk queue for as long as compatibility requires it. Maintain distinct SUB and ZEX semantics and first-class invocation by extension. A unified framework is accepted as design direction, not proof that a single engine can replace the legacy command source or approval of a particular script language, parser, queue adapter, placement, or retirement of SUBMIT/XSUB.

## Alternatives

Implement conditional scripting immediately in the fixed CCP; deferred pending dynamic CPX so the design need not be reworked around the temporary command processor. Implement it as a new core or BDOS function; not preferred because scripting is command-level behavior, consistent with EDR-0322. Completely separate SUBMIT/XSUB and ZEX implementations would preserve independence but duplicate common machinery. Immediately substituting ZEX for SUBMIT would risk changes in legacy queue and application-input behavior. The owner endorsed investigating shared execution infrastructure with distinct compatibility front ends; compare sharing a dispatcher with separate command-source providers versus deeper implementation consolidation, measuring equivalent legacy behavior before any substitution. Preserve distinctions such as original queue and application-input behavior.

## Reason

A qualified extensible command processor should permit flow-control and scripting features to evolve without baking language syntax into the core or requiring an alternate CCP to duplicate implementation. SUBMIT source syntax overlap does not establish full operational compatibility: DRI SUBMIT produces a disk-backed command queue and legacy programs can rely on its cancellation and XSUB behavior; historical ZEX consumes a memory-resident stream, has extra control directives, and may differ in precedence and execution semantics. Preserve existing contracts until evidence supports a compatible shared implementation.

## Consequences

Keep the advanced scripting implementation deferred until dynamic CPX is functional; the independent dynamic CCP/CPX work continues in its own thread. Transfer design exploration and compatibility research to the dedicated FCP thread. Scope the language and legacy compatibility contract, compare common framework approaches once CPX works, measure memory/placement and qualify normal commands, original SUBMIT/XSUB, native script behavior and interoperability on both platform/TPA profiles. No code change, ABI, release assignment, original SUBMIT retirement, new core requirement or independent assessment is established here.

## Evidence

Current Banked roadmap: https://github.com/CPMArchives/BetterCPM-Banked/blob/e18bb1902c243f3b94483d509bf83ce69d16191f/docs/engineering/BANKED-1.x-ROADMAP.md. Historical ZCPR3 The Manual, flow-control and ZEX command-file sections: https://oldcomputers-ddns.org/public/pub/manuals/zcpr/zcpr3_the_manual_%28ocr%29.pdf. Z-System User's Guide, ZEX directive and command-file sections: https://oldcomputers-ddns.org/public/pub/manuals/zcpr/zsystem_users_guide.pdf. DRI CP/M 2.2 feature manual, section 1.6.7: https://www.cpm.z80.de/manuals/archive/cpm22htm/ch1.htm. Evidence is documentary; no emulator tests, implementation or new compatibility qualification were carried out.
