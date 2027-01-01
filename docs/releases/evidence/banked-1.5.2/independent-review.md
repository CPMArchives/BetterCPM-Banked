# Banked 1.5.2 independent Engineering Assurance review

1 January 2027 · Independent Codex reviewer · CPMArchives/BetterCPM-Banked PR #158

**Recommendation.** Support the maintenance correction for integration at the reviewed head. I found no blocking product defect. Hold publication pending central disposition of the decision candidate, a successful family release check and explicit release authorization. The local preview is unsuitable for direct publication. This assessment does not authorize a merge, tag, upload or deployment.

| Role | Git revision |
| --- | --- |
| Base | `c6665f298b28b8510a033825668422a6b301165a` |
| Clean source used for the independent build | `1ecec959d5ec92bd44ffeb64607a83029c8b5fbd` |
| Reviewed head | `b6c39f85506b8193b0817c85d4f8dd449e21bb57` |

I confirmed ancestry and inspected the staged product changes, release assembler, qualification changes, evidence and pending decision. Later commits add qualification tooling and evidence. All 16 tracked source digests agree between the packaged and reviewed revisions. The two checkouts remained clean. This review covers the six archives identified by the [independent build hashes](independent-review/rebuilt.log).

## Findings

- **Release hold.** The decision checker validated 1,175 permanent records with one local candidate pending. The supplied strict release check stops on that pending record. The decision register test suite ran eight tests with one skipped. The two startup identity tests passed, including rejection of misleading VER output.
- **Website staging.** The preview deliberately retains 1.5.1 navigation, release notes, download destinations and the console script query string `v=151`. The actual local disks, adapter and console titles target 1.5.2. Deploying this tree unchanged could load a cached adapter or send users to older kits. At any separately authorized site update, change the asset cache key, reconcile links and visible copy, and recheck the deployed response hashes and cold boots.
- **Runtime limits.** The alternate RomWBW simulator returns priorONE where the qualification simulator returns priorTWO. Both releases show the same split in the four retained history logs. That comparison supports no new history regression in this patch. It leaves the alternate environment unresolved. Longer host waits, retries and retained successful invocations do not establish timing margins or a clean first pass under concurrency.
- **Test maintenance.** Several terminal expectations interpolate a dotted version into a regular expression without escaping periods. Their matching is broader than literal comparison. The current release has independent exact byte and transcript evidence. Escape the version in future terminal expectations. Keep the explicit 1.5.2 target when reproducing this review because historical qualification defaults to 1.5.1.
- **Space.** The startup text consumes the original fixed fields. The upper slice loader has only 45 spare bytes on each geometry and the HD1K lower section has 48. Recheck space and entry points before extending the label or loader.

## Independent checks

1. I built from the clean pinned checkout with the existing input kit, Python bytecode disabled and no inherited PYTHONPATH. I assembled fresh kits using the digest-checked 1.5.1 templates and the recorded stock ROM. All 20 images matched both supplied builds. All six ZIPs, SHA256SUMS and provenance were byte-identical across all three runs. I regenerated the [layout catalog](independent-review/layout.json) and matched it byte for byte. I separately verified CCP CRC, input buffer, continuation, common-memory boundary and seven RSX slots in the fresh outputs.
2. I checked names, member contents, internal and external checksums, extracted files, provenance and source links for all six archives. Across all 20 image pairs, an independent directory reader found exactly five changed files per image, BANKED.TXT, INFO.COM, RCP.CPX, STAT.COM and VER.COM. The CCP-related B2 files were unchanged. The banner at CC02h in each raw image occupies its prior field. Metadata changes outside the banner are recorded in the [archive audit](independent-review/audit.log). Both Standalone images preserve slices 1 through 15 byte for byte.
3. I decoded both browser installer payloads in both editions. All four matched their corresponding HD512 or HD1K images. I walked the directory extents, compared every native PAK block and kernel tail to the disk and verified each CRC table in INSTALL.COM. The [media checks](independent-review/check-media.log) also cover the exact 24 native cases, 24 shell cases, 73 input results, 230 overlay and neighboring guard pairs, and eight queue results.
4. I checked all 134 original and archived log hash pairs, including startup order and version in 64 terminal files. I reviewed the retained launcher, SDK, installer, browser, regression and history evidence. The 38 regression results include retained and repeated invocations. I did not independently rerun the complete private emulator, Chromium or installation campaigns.
5. Each preview gzip or E5-padded raw file reconstructed its exact package disk. I checked the eight media files and embedded offline copies, matched the JavaScript and CSS payloads, and checked the recorded browser observations. My [direct Node guest test](independent-review/guest.cjs) bypassed the introductory demo, booted each encoding separately and collected fresh output for each command. [All eight boots](independent-review/guest.log) passed startup, INFO, VER, VER /V with expected TPA, TYPE BANKED.TXT and STAT MEM. RomWBW reports HBIOS on its memory map as designed. The separate project runner replayed all 42 sequential gzip examples. The direct test is independent of its terminal assertions.

## Decision assessment and scope

**Supported** for the unnumbered candidate `2027-01-01-banked152-release-identity` at the reviewed revision. Staging the product identifier before legacy substitutions fixes the guest on all media, keeps utility versions separate and preserves the console footprint. Testing startup before the demo addresses the specific blind spot. The data support retaining EDR-1173 and the existing association and reader layout. I found no additional material product decision requiring a new record. This is review evidence for the central editor. No register status or identifier was changed.

The independent build shares the existing toolchain, seed kit, ROM and released templates. The guest tests use the project emulators. They do not establish physical hardware behavior, sustained timing, lossless unpaced serial input or behavior on a public website. A changed package or source revision needs a corresponding comparison before relying on this assessment.

## Addendum · 1 January 2027

**Dotted-version finding closed.** I reviewed the seven test-only files changed between the original reviewed head and `f5cea830a3cc5d681d9b9c10d241e3bb95b66fd3`. The launcher, Standalone, queue and shell checks now escape literal periods. Three identity tests passed for each of 1.5.1 and 1.5.2. I isolated the actual output following each VER and VER /V command in 44 retained terminals. The [reply audit](independent-review/versions.log) matched all 55 replies and rejected 275 controls with altered separators or older versions. This was a replay of retained replies. No build input changed.

The [project Node replay](independent-review/live-replay.log) finished with exit status zero. Its 98 lines matched the committed log byte for byte, covering all eight startups, 42 sequential gzip examples, 42 fresh-session raw examples and both memory sizes with each encoding. My integration recommendation extends to the new head. The publication hold and scope limits remain.
