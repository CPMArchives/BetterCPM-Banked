# Link CONFIG associations with the Banked three-level shell profile

Subject: Banked CCP and configuration
Category: Build integration
History: Experimental
Implementation: Implemented
Assessment: Unassessed
Record: 26 December 2026. Owner requested autonomous integration and emulator qualification. The implementer selected the profile boundary and CLI.
Related: EDR-0080, EDR-0098, EDR-0293, EDR-0861

## Context

The association study altered a finished CONFIG binary and installed trial utilities separately. The 1.3 shell branch has additional interrupted-handoff recovery. Integrate both into reproducible media without displacing that recovery or changing standard builds.

## Decision

Use an optional associations profile on the shell media builder. Link CONFIG at source level and include the A0 resolver on the system disk. Enable the resolver at boot in this profile. New media have no registered associations. Retain the private command interface and sequential overlays from the placement study.

## Alternatives

Padding CONFIG to a fixed address wastes disk space. Shipping separate manual installation steps risks mismatched versions. Enabling the new resolver in every image would change existing default builds before integration review.

## Reason

The profile gives both memory layouts the same configuration mechanism and preserves the shell manager's current recovery path.

## Consequences

The ECP entry consumes all 167 available bytes. The reply handler occupies the 112 bytes below the launch state. Link checks protect those boundaries and the CCP return address. This choice reserves no additional TPA. It adds lookup I/O on misses. Review the private ECP contract alongside the independently developed accounting work before general release.

## Evidence

The placement study is recorded in Banked PR 39 at e148fa5f. The shell base is 8b4463d1. The integrated build uses tools/build_banked_shells.py with --associations. The 62K and 63K cpmsim disks and both boots of the combined RomWBW disk executed CONFIG and an associated full-TPA program three shell levels deep. Two complete media builds matched byte for byte. The four individual layouts matched the resident regions in their unmodified shell controls. Both bundled and original DRI SUBMIT processed a script from B7 while executing its commands in A4. The 63K resident MMS slot holds 512 code bytes on cpmsim and 506 plus six padding bytes on emulated RomWBW. The 62K fallback has no active MMS. These tests used disposable emulator images. No independent assessment, hardware test or release authorization is implied.
