# Superseded initial Banked 1.5.1 developer evidence

**Superseded:** independent review subsequently found a retained SHLL continuation
caller still targeting the new input buffer in revision fa9411c0. These passing
observations missed that path and are not release qualification. The corrected
binding and renewed package/readiness evidence are tracked in PR #150. Original
observations are retained to preserve the investigation history.


This is developer emulator evidence, not independent assessment or release
approval. The correction is based on the 1.5 release tag; no 1.6 guest code is
included. See the [engineering report](../../2026-12-31-banked151-association-correction.md)
and [reproduction instructions](../../../../tools/association151/README.md).

- **20 composed images:** `layout.json` records separate reassembly, installed
  CCP/B2 checksum checks, TPA and seven-admission assertions, and byte-exact
  comparisons of common/MMS components with released media. MMS remains 512
  resident bytes on cpmsim and 506 on RomWBW, within the existing 512-byte slots.
- **81 input/queue cases:** 73 input cases and eight transactional queue cases.
  Native direct/association pairs cover both emulators at plain 63K, MMS 63K,
  TCAP 63K and 62K. Other rows cover empty/short/full input, repeated editing,
  explicit warm exit, cancellation after clearing the line, cross-drive return,
  active ANSI input and adjacent retained-code integrity.
- **230 full-overlay snapshots:** every instruction and saved drive/user byte
  remains checked; only the synthetic S fixture's queue flag may clear on
  restoration. The 92 guard snapshots additionally compare the six retained jump
  bytes immediately above the new buffer. No unexpected changes occurred.
- **38 retained regression invocations:** `regression/` covers reader selection
  and refusal, CPX persistence/rollback/interruption, stacks and session state,
  nested shells/ECP, TCAP, MMS/driver coexistence, seven services, maximum COM,
  oversize refusal and B2 backup recovery. Each log ends with its success marker.

The retained regression used the layout build before updating version labels.
`version-binding.json` maps its 20 image hashes to the final versioned images.
Boot tracks and directory entries are identical. Exactly ten bytes per image
change, confined to RCP.CPX, VER.COM and BANKED.TXT. The final versioned images
received the 81-case input/queue campaign, including resident VER and VER /V.

`controls/` contains fresh released-media controls: associated failure and direct
success on each ordinary emulator, plus a cpmsim byte observer that detects ten
changed association bytes from eight characters. The original investigation's
32 observations and 13-input capacity experiment were validated separately.
`provenance.json` pins its immutable GitHub blobs, observer/runtime hashes and
stock ROM identity. All 58 cpmsim observer input files match the published 1.5
runtime. Observer instruments read memory and do not patch guest code or inject
interrupts; their runs establish no timing bounds.

`queues-cp/` and `queues-rc/` retain raw terminal bytes and final directory
listings for native SUBMIT, publication after full input, and interruption before
and after queue close. Terminal files may contain non-UTF-8 UART bytes. Synthetic
fixtures operate on disposable copies. No persistent-damage claim is made.

Check the collected input rows with assertions enabled:

```sh
python3 -B tools/association151/check.py docs/engineering/evidence/association151
```

SHA256SUMS covers the evidence files. Scoped Git attributes preserve their exact
bytes and treat raw terminal captures as binary. Host paths have been removed. Full release
ZIP/installer/upgrade and combined-selector media qualification, physical
hardware, sustained-stream and latency claims are outside these results. Merge
and publication remain on hold.
