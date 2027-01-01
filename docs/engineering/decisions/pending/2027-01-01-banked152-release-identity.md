# Bind Banked startup messages and release checks to one product version

Subject: Banked 1.5.2 release identification
Category: Build and qualification
History: Accepted
Implementation: Implemented
Assessment: Unassessed
Record: 1 January 2027, Banked 1.5.2, owner authorized the maintenance correction and qualification only

## Context

The 1.5.1 guest reported 1.4 at cold boot and in INFO and STAT MEM. The first browser session cleared the startup lines before running VER. Checking only VER missed the inconsistency. The EDR-1173 association correction is unrelated and must remain intact.

## Decision

Use one product version for the staged console, INFO, resident and transient VER, BANKED.TXT, STAT MEM and new release packaging. Preserve the console field width and distinguish cpmsim from RomWBW. Check cold boots before the introductory demo can clear them, including the bootable kits and live disks. Keep independent utility and core versions separate.

## Alternatives

A browser substitution would leave downloaded systems unchanged. Replacing published archives in place would invalidate checksums. A global substitution would mislabel utilities and historical builds.

## Reason

Matching guest identifiers must survive boot, session changes, reset and installation. The implementation keeps the original console footprint to avoid moving following entry points.

## Consequences

Rebuild the system and provider images together. Recheck the supported profiles, selectors, installers and both live encodings. Longer future identifiers require a fresh space review. No release, deployment, assessment or architecture change is authorized by this entry.

## Evidence

See the [1.5.1 staging rule](https://github.com/CPMArchives/BetterCPM-Banked/blob/banked-v1.5.1/tools/check_banked_hbios_62k.py#L294-L298), tools/banked_version.py, packaging/banked-1.5.2/qualified-images.json and the 1.5.2 release notes. Emulator results do not establish hardware timing.
