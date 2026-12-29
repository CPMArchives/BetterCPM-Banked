# MMS minimum RAM and zero-pool compatibility — feasibility results

29 December 2026 · BetterCP/M Banked 1.3.1 · Experimental only

**Recommendation: pursue a stateless zero-capacity implementation for explicitly selected 63K configurations; do not make it the default or treat this as release qualification.** A complete allocator can function with a 32 KiB managed pool on both tested allocator implementations. A 64 KiB gross pool cannot supply a 64 KiB object; 96 KiB can. The Model 4's proposed 128 KiB core remains a mapping and porting hypothesis. 256 KiB is a prudent initial practical target, not a demonstrated universal minimum.

Scope: [handoff](https://github.com/CPMArchives/BetterCPM-Banked/blob/4151a62156cbc6355b9df136905af6edba1a5f44/docs/engineering/BetterCPM-Banked-MMS-Minimum-Handoff.md), base f4a66c59be1e3c811e97d641c0565509961434fb, [Q10](../../specifications/MMS-Q10-INTERFACE.md), [deployment](MMS-DEPLOYMENT.md), EDR-0861. All modifications are private test media and study builders; no production source, installer, ABI, distribution, storage ownership or minimum-hardware policy is changed. The CCP split study is not integrated.

## 1. Distinguish four thresholds

| Question | Native cpmsim, 36 KiB private windows | Stock RomWBW RCZ80_std 3.6.0, 32 KiB pages |
|---|---|---|
| Boot the existing core + compatibility interface | 12 private banks + common = 460 KiB tested, 0 managed; explicit stub works | 512 KiB stock machine boots with zero managed; inactive control only; stub not yet ported |
| Unmodified full installer | Requires 16 private banks = 604 KiB, banks 12–15 = 128 KiB managed. 15 and 12 both decline; source requires at least 16 | 512 KiB stock platform; exclusive initialized, detached, empty MD0 (256 KiB raw, 248 KiB managed); no claim = unavailable |
| Complete allocator, smallest tested pool | 13 private banks = 496 KiB, 32 KiB managed; 12 has no spare pool bank | 32 KiB managed cap exercised on the full 512 KiB host; not a smaller physical machine |
| 64 KiB object | 15 private banks = 568 KiB, 96 KiB managed; 14-bank 64 KiB pool insufficient | 96 KiB managed cap on 512 KiB; exact 64 KiB request confirmed, 64 KiB cap returns SPACE |
| Provisional general-use starting point | Existing stock 16-bank configuration, retain storage | Existing 512 KiB stock configuration, only opt-in claim on expendable MD0 |

The 12-bank cpmsim base includes its existing eight RAM-disk banks and loader reservation. The three private working banks (OS, application, services) plus 28 KiB shared region make a **136 KiB** working core at MMU split 9000h, not 128 KiB. A switched window is 36 KiB but the allocator uses only 32 KiB per pool bank. Removing RAM-disk/loader reservations or switching geometry is a separate design/porting question. The experiment varies the boot bank-count boundary and allocator indices, not native emulator hardware design; the native host still provides backing RAM. No access to higher banks is intentionally available to the reduced allocator. These are configured physical address-space budgets, not proof of reduced physical silicon.

On stock RomWBW, HBIOS reports 16 × 32 KiB (512 KiB), three HBIOS application banks, and firmware/OS reservations. The full original claim and blocked-provider protocol are retained. MD0 owns eight pages = 256 KiB; its directory charge of 8 KiB is outside the pool; 248 KiB is available to MMS. The 32/64/96 KiB experiments mark all other pool units unavailable; they neither transfer those excluded pages to other services nor prove reduced physical RAM operation. Do not subdivide or repurpose MD0 on the basis of this experiment.

## 2. Exact idle and single-object accounting

All sizes below are bytes. MAXALLOC is the largest observed whole-object request written and independently reread across every 1 KiB chunk (or shorter final chunk) and released. Every row with an active pool regains exactly idle free after warm return, a leaked object and an abandoned borrow. The object costs an additional 256 bytes of dynamic metadata at peak. The pinned 8,704-byte region includes the banked service tail (1,320 cpmsim; 1,385 RomWBW). The implementation also reuses the existing 768-byte switcher, transient installer and 40-byte early Bank 0 area; cold reader temporarily borrows two 127-byte CCP buffers. None of these costs is charged twice. Request blocks, owner output and test buffers are in the caller's TPA.

| Target / profile | Managed | Fixed bitmap | Pinned | Free idle | Initial MAXALLOC | Exact 64 KiB eligible |
|---|---:|---:|---:|---:|---:|---|
| cpmsim 12-bank absent | 0 | — | — | — | — | No interface |
| cpmsim 12-bank stub | 0 | 0 | 0 | 0 | 0 | No |
| cpmsim 13-bank | 32,768 | 128 | 8,704 | 23,936 | 23,680 | No |
| cpmsim 14-bank | 65,536 | 128 | 8,704 | 56,704 | 56,448 | No |
| cpmsim 15-bank | 98,304 | 128 | 8,704 | 89,472 | 89,216 | Yes |
| cpmsim 16-bank | 131,072 | 128 | 8,704 | 122,240 | 121,984 | Yes |
| RC stock unclaimed | 0 | — | — | — | — | No interface |
| RC 32 KiB cap | 32,768 | 256 | 8,704 | 23,808 | 23,552 | No |
| RC 64 KiB cap | 65,536 | 256 | 8,704 | 56,576 | 56,320 | No |
| RC 96 KiB cap | 98,304 | 256 | 8,704 | 89,344 | 89,088 | Yes |
| RC stock claim | 253,952 | 256 | 8,704 | 244,992 | 244,736 | Yes |

MAP is not MAXALLOC: one extent in one mapping page, at most 32 KiB by geometry, and less where page occupancy/fragmentation requires. The HIGH regression verifies the actual small direct borrow and restoration, rejected cross-page 33,000-byte span on pools able to grant the object, and SPACE in the single-page case. The exact maximum contiguous mapping is not independently swept here; do not represent the geometric upper bound as a measured guaranteed mapping size.

## 3. Zero-capacity alternative

| State | Existing 180 discovery | 190 | User display |
|---|---|---|---|
| Plain 63K / inactive or declined MMS-enabled 63K | Not recognized | No installed ABI | MMS unavailable |
| 62K fallback | Standard SDK stops at wrong gateway signature | Do not probe | MMS unavailable |
| Explicit cpmsim zero-pool prototype | MM, 1.0 | Valid stateless results below | MMS active, Managed 0, Free 0, MAXALLOC 0 |
| Full allocator, free space exhausted | MM, 1.0 | INFO managed >0 and free / MAXALLOC reflect allocations; FREE restores capacity | Active with zero free |
| Damaged full installation | Startup guard declines or live service faults (FAULT 0D; cold recovery) | Do not convert into successful zero INFO | Existing recovery/failure reporting |

Existing absence costs zero additional MMS bytes. A version-only discovery handler was estimated at 24 bytes plus 3-byte dispatch redirect, but is not recommended: MMS 1.0 promises mandatory Function 190 semantics. A stateless handler costs **335 bytes** plus **4** for the recovery-map initializer and **7** for the retained legacy fallback = **346 bytes** of the existing 512-byte slot; 166 bytes of padding remain. The static dispatch uses a three-byte JP in an existing instruction area; the early startup-hook operand changes by two bytes without expanding the core. The 768-byte existing switcher is retained, no extra bank, metadata, startup command, owner table, mapping machinery or persistent storage needed. The initial experimental overwrite of the recovery initializer prevented boot; retaining it fixed that failure. Full fixed component: cpmsim 512 bytes; RomWBW 506 bytes in the 512-byte slot. All measured 63K cases still execute a 64,512-byte COM through FCFFh; plain/fallback 62K executes 63,488 bytes.

### Response matrix (well-formed blocks, no active mapping)

| Selector | Request | Capacity-zero prototype |
|---:|---|---|
| 0 | ALLOC | SPACE 09 for positive representable size; zero/out-of-range RANGE 04 |
| 1 | FREE | HANDLE 05 |
| 2 | READ | HANDLE 05; no payload write |
| 3 | WRITE | HANDLE 05 |
| 4 | FILL | HANDLE 05 |
| 5 | COPY | HANDLE 05 |
| 6 | QUERY | HANDLE 05; no output changes |
| 7 | RESIZE | HANDLE 05 |
| 8 | RESERVE | SPACE 09 or RANGE 04, same as ALLOC |
| 9 | TRANSFER | HANDLE 05; no new handle |
| 10 | INFO 34 | OK 00; version 0100h, unit 128, backend unspecified, all other fields zero |
| 10 | INFO 4 | OK 00; 1,536-byte owner report zeroed, after address and overlap checks |
| 11 | FREEALL | OK 00, nothing to release |
| 12 | MAXALLOC | OK 00, four zero bytes |
| 13 | MAP | HANDLE 05; no borrowed mapping |
| 14 | UNMAP | Direct FD00h B=14, C=190, DE=0: STATE 07, no live mapping; ordinary selector 14: BADOP 01 |

Check header address first, selector then exact length then complete span, before reading body. Output preservation and normal no-borrow state are verified; the test covers bad lengths for all selectors, address/overlap boundaries, report guards, and all 65,536 Function 180 keys. Multiple invalid body operands are not guaranteed a particular error order; handle validation precedes object ranges. Important remaining compatibility exceptions: the current production positive-size representation rejects 8 MiB exactly although the interface describes an 8 MiB ceiling; the prototype mirrors this and needs an explicit boundary decision rather than silently changing it. Distinguishing malformed direct UNMAP arguments from ordinary malformed entry is not yet qualified. Interrupt state and busy/reentry behavior need dedicated qualification, and the 62K profile deliberately remains absent. The RC landing gateway displaces the top application page: a byte-for-byte port of this high-memory decoder is unsafe until its caller-page access and return path are proved. Do not ship the cpmsim prototype as portable source.

The unmodified SDK discovery probe recognizes the stub and prints zero free; existing STAT and CONFIG accept zero accounting. The recommended final operator wording is "MMS installed — no allocatable pool", not "MMS unavailable" and not a claim of allocatable storage. No ABI flag is needed for the observed distinction; if policy requires a separate capability flag, submit it for owner approval. A low-memory program should discover, query and choose a conventional TPA path; an extended-memory-dependent program should report insufficient memory and preserve the request outputs. Never auto-install this interface on a suppressed/failed MMS boot without proving the reason is intentionally zero capacity.

## 4. Qualification results and gaps

Native cpmsim and RCZ80_std emulator cases (non-ASCII console bytes rendered as hexadecimal escapes) are recorded under [evidence](evidence/mms-minimum/). The study used release-aligned 1.3.1 media (not modified production sources). All seven cpmsim cases (12, 13, 14, 15, 16 bank MMS profile and both plain profiles), seven RomWBW cases (unclaimed, 32/64/96 KiB caps, full claim, plain 63K, forced 62K) and the explicit cpmsim stub campaign passed the principal tests.

Active cases exercised malformed request blocks, boundary sizes, exhaustion, handle rejection, grant/transfer through the private synthetic-owner fixture, map/unmap, cross-page refusal, two-invocation lifetime, leakage and abandoned map cleanup, write/read of full MAXALLOC, STAT/CONFIG, BIG, RSX LIST and CPX LIST. Cold on cpmsim restores idle capacity; cold on RC releases MD0 and the disk can be assigned and read as empty. Existing ordinary 62K/63K command execution and BDOS compatibility test BIG/MAX62 pass. The 1.3.1 baseline carries the fixed CCP, so CPX LIST correctly reports no dynamic slots; reconstructing dynamic CPX packages is not qualified here. The separate CCP experiment remains out of scope. Additional native tests on all eleven 63K cases (five cpmsim configurations, stub, five RC configurations) confirmed conventional TPA fallback where no MMS pool is available, and the exact 65,536-byte request in all eight active cases. The 32/64 KiB pools returned SPACE. The 96 KiB and stock pools granted the object, wrote and independently reread it, and freed it.

Nested shells on each of these eleven configurations completed Push 1–3, BIG, and Pop 3–1, followed by SHLL unload. Separate fresh boots admitted seven optional large RSX leaves, rejected the eighth, verified leaf seven's retained counter around BIG, and executed the unchanged SDK MAP example (active pool success; absent/zero-pool refusal). All eleven separate extension cases passed. The combined sequence (load and unload shell, then admit seven leaves without cold restart) rejected the group on every configuration, including both stock full pools and absence controls. This is an observed baseline order dependence; root cause and whether this violates the admission contract need separate investigation. Do not claim the combined test passed or blame the reduced allocator. Original combined-failure and fresh-boot transcripts are included. The immediately smaller 15-bank unmodified cpmsim installer was also tested and declined normally while BIG passed.

Not an independent engineering assurance assessment. The present study does not qualify startup/recovery under the new stub on RC, mapping on a real Model 4, physical RAM reduction on stock RC firmware, physical hardware timings, all fault/reentry paths of the stub, an independent maximum MAP search, a fresh full RC claim/restart fault matrix at each cap, or the full independent distribution test suites. Existing deployment regressions remain relevant baseline evidence, not new runs. A smaller-than-32-KiB managed pool could theoretically run if reservations and layout were reorganized; that is not a demonstrated supported configuration.

## 5. Model 4 projection — not a port result

If the 128 KiB core is achievable with four 32 KiB pages and no other reservation, the arithmetic is:

| Physical RAM | Gross extra | Prediction |
|---:|---:|---|
| 128 KiB | 0 KiB | Compatibility interface only |
| 160 KiB | 32 KiB | Full allocator plausible; ~23 KiB single object using current overhead |
| 192 KiB | 64 KiB | Full allocator plausible; <64 KiB single object |
| 224 KiB | 96 KiB | 64 KiB object plausible |
| 256 KiB | 128 KiB | Practical starting point for full MMS; ~119 KiB idle free on cpmsim-like accounting |

Real memory hardware increments, firmware, bank window, common-area placement and reserved storage may move those thresholds upward. Neither existing emulator demonstrates a 128 KiB Banked boot. Do not set 256 KiB as a hardware requirement or promise 160 KiB availability until the platform interface and actual mapping are qualified. Prior Model 4 work is separate from this experiment.

## 6. Reproduce

Run from the pinned Banked checkout with Python 3, the pinned z80asm on PATH and PYTHONPATH=tools. The scripts only write new private images and transcripts. Release media binaries and ROM are deliberately not included. Obtain the exact inputs from existing release assets, and keep ROM/MD0 expendable.

- Banked source: f4a66c59be1e3c811e97d641c0565509961434fb
- Native z80pack: 91fd28eb04e675c2127df88ed3f40675e15282e2, built using tools/build_qualified_cpmsim.py with --profile linear
- EmulatorKit: b145b9003d94af73f92cca7f73c0ab1c6be6951d, using tools/rc2014/build-usb.sh
- RCZ80_std.rom (RomWBW 3.6.0) SHA256 d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb
- 1.3.1 Standalone-MMS ZIP SHA256 6a8f63c94d19d9f74c4faf1f60f4dda7afc608411a15d090b81edfda2fbcc427
- 1.3.1 Standalone ZIP SHA256 cb9cd31880a894f693f3f9b27eb11be2b835d841d38e5ad79407cb23d35bf613
- Uncompressed tracked website MMS/63/62 images SHA256 respectively d9e5256b31713e58ba68a336bfe89b856e3b5594fb9cec919f7c374aa719ab90, 4000c7845fa2ee9c4357d6120963da97cd092c5180fd6f7911a0daa12d0eee32, 44e31eb8bb74648a6d436b397399cb6a63776e5d7aef38ba07a59c5dfb2413f0

```sh
export PYTHONPATH=tools
S=tools/studies/mmsminimum
mkdir -p "$OUT"
for n in 0 1 2 3 4; do python3 "$S/reduced.py" "$OUT/case-$n.dsk" mms "$n"; done
python3 "$S/reduced.py" "$OUT/stock15.dsk" stock15 0
for n in 62 63; do python3 "$S/reduced.py" "$OUT/plain$n.dsk" "$n" 0; done
python3 "$S/stub.py" "$OUT/stub.dsk" "$OUT/case-0.dsk"
python3 "$S/run.py" "$CPMSIM" "$OUT" case-0 case-1 case-2 case-3 case-4 plain62 plain63 stock15
python3 "$S/runstub.py" "$CPMSIM" "$OUT"
for n in 0 1 2 3 8; do python3 "$S/rc.py" "$MMSZIP" "$OUT/rc-$n.ide" "$n"; done
python3 "$S/rc.py" "$PLAINZIP" "$OUT/rc-plain.ide" 0
python3 "$S/runrc.py" "$RC2014" "$ROM" "$OUT" 0 1 2 3 8 plain 62
for tag in case-0 case-1 case-2 case-3 case-4 stub; do
  python3 "$S/extra.py" "$OUT/$tag.dsk" "$OUT/extra-$tag.dsk" 0 1
done
for tag in rc-0 rc-1 rc-2 rc-3 rc-8; do
  python3 "$S/extra.py" "$OUT/$tag.ide" "$OUT/extra-$tag.ide" 1 1
done
python3 "$S/runextra.py" "$OUT" "$CPMSIM" "$RC2014" "$ROM" extensions case-0 case-1 case-2 case-3 case-4 stub rc-0 rc-1 rc-2 rc-3 rc-8
python3 "$S/runextra.py" "$OUT" "$CPMSIM" "$RC2014" "$ROM" shells case-0 case-1 case-2 case-3 case-4 stub rc-0 rc-1 rc-2 rc-3 rc-8
# The combined sequence is an observed failure; expect a nonzero exit.
python3 "$S/runextra.py" "$OUT" "$CPMSIM" "$RC2014" "$ROM" combined case-0 case-4 stub rc-0 rc-8
```

The builders compare the original installer/fixed component to release bytes before experimental modification, preserve reserved placement and recalculate the relevant checksums. RomWBW capped tests modify only private files in the claimed pool, retaining the stock firmware and full claim/recovery protocol. The test guest uses synthetic secondary owners only inside the private tests; this is not an application ABI.

## 7. Next steps and owner decisions

1. Continue experimental RC stateless implementation using the existing checked page-access/landing path and verify its exact cost and return state; keep 62K absent pending independent policy.
2. Complete negative startup and recovery, malformed direct UNMAP, exact size boundary and interrupt/reentry tests; sweep contiguous MAP maximum and fragmented allocations if required.
3. Qualify the actual 128 KiB Model 4 core and platform geometry before committing to a minimum. If a physical configuration is supported only at discrete RAM sizes, report actual available products separately from architectural arithmetic.
4. Investigate the existing RSX admission order dependence separately.
5. Once the above is complete, compare explicit zero/no-pool profile against automatic safe detection. Owner judgment required before changing public ABI, adopting default installed-zero policy, minimum hardware or disk ownership.

**Disposition:** promising feasibility; hold production integration pending platform-specific completion and qualification. No merge, release, or permanent EDR number requested.
