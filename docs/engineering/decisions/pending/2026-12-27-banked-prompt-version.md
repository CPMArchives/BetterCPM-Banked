# Derive the prompt version from the Banked boot banner

Subject: BetterCP/M Banked command processor and release media
Category: Build and compatibility
History: Accepted
Implementation: Implemented
Assessment: Unassessed
Record: 27 December 2026. Banked 1.3 follow-up. Owner requested accurate $V and HELP PROMPT. Build integration chosen by the implementer.

## Context

The default CCP displayed 1.0 even on systems that signed on as 1.3. The version in VER also depended on an independent release substitution.

## Decision

Read the version from the staged Banked console banner when assembling the CCP and preparing release media. Use the token for the existing zero-terminated prompt field, the release utility substitutions and the disk note. Reject a missing or ambiguous banner. Include PROMPT in the shared Banked HELP library.

## Alternatives

Updating the literal at each release would repeat the problem. BDOS function 12 reports CP/M compatibility. Reading the sign-on text at runtime would couple the CCP to the location and availability of console code.

## Reason

The staged banner already identifies the OS build after platform and release edits. Assembly-time generation keeps disk reads and additional resident code out of prompt rendering.

## Consequences

Matching builds share the version. Separately transplanted CCP or VER binaries retain their build identity. Banner syntax changes require a build check. Longer versions still need the existing CCP size and layout checks.

## Evidence

Run tools/test_cpmsim_prompt.exp with 62, 63 and mms in a fresh cpmsim kit. Each profile displayed HELP PROMPT, matched the sign-on in $O $V and VER, restored the default and exited. Tests used isolated linked profiles and fresh copies of the held r2 disks with the rebuilt prompt segment, CCP checksum and HELP library. In a separate 62K test build with the staged version changed to 7.4, VER initially stayed at 1.3. After sharing the source, all three displays read 7.4. No RomWBW or public media update was tested.
