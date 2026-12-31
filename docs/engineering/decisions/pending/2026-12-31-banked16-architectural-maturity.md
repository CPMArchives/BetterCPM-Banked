# Make Banked 1.6 an architectural maturity release

Subject: BetterCP/M Banked 1.6 programme scope
Category: Architecture
History: Accepted
Implementation: In progress
Assessment: Unassessed
Record: 31 December 2026. The owner approved the release direction and review scope. Individual redesigns remain subject to engineering evidence.
Related: EDR-0976, EDR-1167

## Context

The Banked 1.x roadmap previously assigned TED, HELP and terminal expansion to 1.6. The CCP investigation exposed dependencies between command policy, session storage, bank mappings and build-time placement that local optimizations alone could leave intact.

## Decision

Make 1.6 an architectural maturity release with no major new user-facing features. Begin with the CCP and review BDOS, BIOS, banking, RSX and CPX mechanisms, MMS, device drivers, storage and the build system. Assess simplicity, elegance, modularity, efficiency, portability and reliability. Keep sound implementations. Preserve the previous expansion proposals without assigning another release.

## Alternatives

Restrict the work to the CCP, continue the earlier feature schedule, or replace every subsystem. The first two leave cross-subsystem dependencies largely unexamined. A general rewrite would discard qualified behavior without evidence of a corresponding benefit.

## Reason

A clear owner for mutable state and a small set of explicit interfaces make future maintenance and ports easier. A local speed or size improvement can conceal tighter dependencies, longer service gaps or more fragile recovery.

## Consequences

Review does not authorize deployment of a particular prototype or automatically reopen completed qualification. Preserve application compatibility, storage ownership and recovery, 63 KiB and 62 KiB profiles, the 512-byte resident MMS limit, seven cumulative RSX admissions and the existing bank and firmware requirements on cpmsim and RomWBW. Record consequential design changes separately. The Coordinator retains merger and publication authority.

## Evidence

[Revised roadmap](../../BANKED-1.x-ROADMAP.md#16--architectural-maturity), [Phase A audit](https://github.com/CPMArchives/BetterCPM-Banked/pull/141), [kernel experiments](https://github.com/CPMArchives/BetterCPM-Banked/pull/143) and [command environment study](https://github.com/CPMArchives/BetterCPM-Banked/pull/145). The studies are developer evidence. They do not establish completion of the system-wide review or independent qualification.
