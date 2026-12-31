# Independent bounded release assurance — corrected Banked 1.5.1

Reviewed source revision: 15025239a52890595104f8063cd0a9e5e1f5dda0, clean checkout verified after review. Exact hashes of reviewed source files are in source-sha256.json. The complete fresh source build began before the final documentation/packaging commit; its corrected build-source files match this revision and all resulting image digests match the committed catalog.

Conclusion: no unresolved correctness or release-package integrity finding was identified within this bounded review of the corrected state. The complete source build reproduced all 20 qualified images, and the independent packaging build reproduced all six candidate ZIPs byte-for-byte. This is technical review evidence, not human or organizational sign-off, publication approval, Engineering Assurance status assignment or acceptance of residual risk.

## Scope and restrictions

Read AGENTS.md and the engineering recording guide. Reviewed current corrected staging, split-CCP layout and inbound continuation paths, reader ABI, memory limits, packaging recipe, archive writer, selector/slice transforms, provenance and checksums. Work was read-only in the implementation checkout; evidence and builds are in this temporary directory. No older-version reproduction, adversarial or exploit-style testing, crash cases, malformed-memory tests or execution of input data as instructions was performed. No remote review/comment, publication, tags, device writes, permanent decision IDs or subagents were used.

## Static correctness

The public 257-byte line buffer occupies Bank 0 245Ch–255Ch, followed by the relocated continuation at 255Dh and initialization trampoline at 2560h. The linker moves the private-worker fixup operand to 255Eh. The display completion path and staged SHLL queued-line return target 255Dh. The installed overlay check confirms the corrected continuation bytes and excludes the former binding. Original editor/history callers lie in reclaimed bodies; staged shell lifecycle transforms replace original HINIT branches with session paths, and session initialization targets 2560h. No additional retained caller defect was found in these reviewed paths.

The active replacement-reader record remains 298Ah–2A09h; staging remains 2A0Ah–2A89h. The installer publishes the complete staging record after format/checksum validation, retaining the documented format and addresses. Installer pieces occupy 3C3Fh, 2636h and 2A8Ah with bounded writes, and the linker reserves both reader records. Diagnostic spans exclude owned storage and retain 35 bytes total, with an 18-byte largest span. No extra bank, TPA reduction, resident MMS growth or admission reduction was observed.

An independent layout.py invocation reassembled and compared all 20 supplied corrected composed images. It checked exact installed CCP bytes, both matching B2 SYS/BAK files, zero CCP checksum, 8192-byte B2 size, unchanged common/resident MMS bytes, 62/63 KiB profiles and seven optional RSX admissions. Evidence: layout.json; layout.stderr is empty. Its rows match the final qualified-images.json catalog.

## Fresh source and package builds

The complete corrected build ran independently with the coordinator-supplied CPXStudy/inputs seed and a fresh full-build output directory. All eight profiles built successfully; all 20 composed-image SHA-256 digests exactly match packaging/banked-1.5.1/qualified-images.json. Evidence: full-build.log, full-build-images.json and retained full-build output. This checks staged host/provider generation as well as CCP/B2 relinking. Tool version/locations are in toolchain.txt. The seed itself was supplied by the coordinator; no independently authenticated seed provenance is claimed.

All six supplied 1.5 template ZIPs match their pinned manifest; every internal SHA256SUMS also verified. Evidence: template-verification.json. The template manifest hash is b8ce52be93b8120db38379a137d2d72677ed4f54b8b4ec8a836337651be61275. Upstream retrieval was not repeated independently.

The final recipe requires its revision argument to equal HEAD and requires a clean source tree. Through pair()/combine(), it validates stock RCZ80_std 3.6.0 SHA-256 d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb and CRC 20A7h. It validates every composed image against the committed corrected catalog, assembles under a temporary sibling directory and exposes the complete result by rename. Historical qualification evidence is not used as the final package digest pin.

Using the independently built composed images, the unmodified final recipe independently rebuilt cpmsim, Slices, Slices-MMS, Standalone, Standalone-MMS and SDK candidates. Every ZIP digest exactly matches the coordinator candidate-15025239 output. The audit verifies external/internal manifests, SOURCE.txt, common provenance, unchanged template files, allowed changed/removed files and byte-exact preservation of every non-system standalone slice. Evidence: package-build.log, audit_packages.py, package-audit.json and packages-15025239/SHA256SUMS. Package files have deterministic order/metadata and regenerated manifests. Existing selector, HD512/HD1K, browser installer and native installer transforms are covered by this reproducible build; their runtime behavior is separate below.

## Functional observations and limits

This independent review did not boot guest images or run package/installer/upgrade runtime checks. The coordinator owns ordinary functional emulator qualification of the final corrected package, including SHLL input/return behavior, combined selectors and native installers. Those results require their own evidence and are not represented here as independently observed. The ordinary shell.py recipe was statically reviewed: it validates corrected installed binding before boot, uses printable x input, checks count/content and an application canary, executes normal ECHO through SHRUN and checks restored A4 context. It was not executed by this reviewer.

No physical-hardware, timing, sustained-stream, lossless-input, filesystem durability or installation-approval claim is made. Historical pre-correction campaign results were not treated as qualification of this corrected state. Current accepted hardware/UART/MMS and release-process limits remain outside this review. Merge and publication authority remain with the owner; this report does not grant either.
