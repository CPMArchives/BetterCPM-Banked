# Corrected 1.5.1 candidate evidence

Status: runtime qualification in progress; no release approval.

Candidate source: `15025239a52890595104f8063cd0a9e5e1f5dda0`.
The six ZIPs are local unpublished artifacts, identified by
[package-SHA256SUMS](package-SHA256SUMS) and
[package-provenance.json](package-provenance.json). A later evidence-only commit
does not change their embedded source revision or contents.

The [fresh independent-agent review](independent/report.md) found no unresolved
finding within its corrected-code/reproducibility/package-integrity scope.
Its eight-profile build reproduced all 20 images; its separate package build
reproduced every ZIP byte-for-byte. Functional runtime qualification is recorded
separately and was not independently observed by that reviewer. No human or
organizational assurance sign-off is implied.

The earlier `docs/engineering/evidence/association151` campaign is superseded.
Fresh assurance found a missed SHLL queued-line continuation into the relocated
buffer. The corrected source binds it to 255Dh; source and installed-overlay
checks plus normal SHLL-after-input cases cover that path. Earlier passing tests
must not be substituted for the renewed corrected-image results.

[Central intake](central-intake.md) remains necessary before the strict release
decision check can pass. No permanent EDR number has been assigned here.
Merge and publication remain subject to the owner's explicit approval.

The qualification recipes are retained in `tools/association151/packages/`.
Physical hardware, sustained-stream/timing guarantees and unpaced UART input are
outside this emulator qualification; existing 1.5 limitations remain.
