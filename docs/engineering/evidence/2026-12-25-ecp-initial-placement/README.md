# Native ECP initial placement attempt — stopped pending dedicated workstream

25 December 2026. Source baseline 9d3dea7fee4802bfd3d4ce8ceeb56b223d4b5eb6. The owner authorized an isolated native ECP proof, then directed that development be moved to a separate discussion. No production changes, no emulator execution of the experimental ECP and no TPA qualification occurred.

The experimental patch is intentionally **not a working build**. All four release-profile source builds (cpmsim 62/63 KiB, RC2014/RomWBW 62/63 KiB) reached assembly of the modified CCP and both experimental routines, then the release builder refused a placement overlap. The logged measurements were identical:

| Component | Linked bytes |
|---|---:|
| CCP | 8695 |
| ECP core | 172 |
| ECP reply | 88 |

The CCP carrier is 8704 bytes, including 2 bytes of CRC: 7 bytes of unused carrier payload in this draft, compared with 8 in the earlier reference report. The additional public BDOS branch is five bytes. No common-memory growth was requested. These are component sizes, not a qualified resource budget; the attempted ECP core origin 5F34h overlaps existing drive-query code starting at 5F40h. The release builder caught this on every profile. Source inspection additionally shows that the proposed ECP reply origin 6D95h overlaps the released RSX-stream allocation at 6D98h–6DF3h. Do not use either placement. Avoid treating individual slot slack as free memory: callback stacks, FDF variants, boot/recovery overlays, other runtime owners and slice entry code complicate apparent gaps.

The draft uses fixed A0:ECP.COM, default disabled, and an experimental BDOS 238 selector (not a public ABI). DE=0/1 controls disabled/enabled while idle; a validated 128-byte result packet at DE otherwise supplies 0 for decline, FFh for handled or 1–127 for replacement length followed by text. It classifies the normal loader miss before cancellation, distinguishes qualified/prefixed requests and invalid PATH count, retains CCP_RAW and CCP_DATA rather than allocating two more buffers, dispatches a rewrite on warm return before input acquisition, and suppresses fallback on the replacement. The full 127-byte tail needed a guard against writing a terminator at 0100h in the private bank. These are first-draft experimental choices whose correctness has NOT been tested. The production interface, origin/context, malformed and unavailable drive classification, resolver configuration, exit/failure modes and exact memory ownership remain unsettled. No resolver COM or test harness was assembled yet.

## Reproduction of failed placement (archival, not an instruction to adopt)

Use a fresh checkout at the baseline under a separate lab folder named source. Copy these archived files into the lab folder. Copy ecp-test-core.mac and ecp-test-reply.mac into source/src/banked. Apply initial.patch from source (or execute patch.py from source rather than applying the same changes twice). Before applying the patch, prepare inputs using the baseline tools/build_banked_romwbw.py bootstrap(work, assembler) into the lab folder; the assembler, cpmcp and cpmrm must be on PATH. With build.py and link.py in the lab folder, run python3 build.py cpmsim 62, cpmsim 63, romwbw 62 or romwbw 63. For 63 KiB, build.py applies the supplied release profile layout changes to a disposable tree. Build logs are included, with private paths redacted. The result is intentionally rejected at drive-query overlap, before guest image generation.

The input bootstrap completed using the baseline source, the standard release builder and available Udo Munk assembler/cpmtools. No released media or main branch source was modified. The next step in the new workstream is to audit actual live bank ownership for both profiles, choose non-overlapping checked placements (or reduce/restructure the code), construct the resolver and guest harness, then run four native CCP proofs including the maximum-size COM and failure/queue cases. The initial design proposal is in PR #27. Do not claim the requested feasibility tests succeeded.
