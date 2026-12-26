# BetterCP/M Banked MMS · Q6 access and transfer contract

26 December 2026 · Production specification candidate · Isolated implementations only

## Disposition

On 25 December 2026 the owner [required MAP and UNMAP on every conforming Banked MMS platform](../docs/engineering/decisions/pending/2026-12-25-mms-mandatory-mapping.md). Applications choose whether to use the pair. READ and WRITE remain available. MAP may refuse a particular request when the range or caller layout cannot be mapped safely. This replaces the earlier proposal to make platform support optional.

The owner previously selected eight-byte EXX on the NMI-free cpmsim profile, mapped LDIR on the studied RomWBW RC2014 configuration and individual qualification for other platforms. Those choices stand. Optional cpmsim DMA and the remainder of this contract are proposals for approval. The studies do not install a production MMS.

## Application contract proposed for Q6

1. Identify an allocation by an opaque handle. Identify a range by a zero-based byte offset and byte count. The caller never needs an allocation-unit number, extent, bank selector, physical address, pointer into a descriptor or DMA port.
2. READ transfers object bytes to an ordinary caller buffer. WRITE transfers caller bytes to the object. COPY moves data between objects and supports overlap within one object as if the source were preserved. FILL changes only the named range. QUERY must return logical properties without leaking allocator handles or addresses. The private test descriptor must be filtered before any public binding.
3. MAP requests a single contiguous range within one extent and one hardware page. Reject unsafe placement or an invalid span. Keep the mapping exclusive until matching owner UNMAP restores the original mapping and workspace. The client must keep executing code, live stack and required data visible throughout, avoid OS calls and release before switching tasks. The private entry, operation numbers and packet layout remain experimental.
4. Complete calls synchronously. Before changing data, check the handle, access rights, reservation state, exact logical lengths and caller buffer. Check both ends of COPY. Perform non-wrapping bounds checks using offset ≤ size and count ≤ size − offset. A validated zero count transfers nothing, including at end of object. No padding after the logical end is accessible.
5. Resolve logical ranges against current extents. Split at discontinuities and device limits. Only coalesce physical spans after proving contiguity on both sides. Partial writes must preserve neighboring bytes. A complete overwrite may skip the preliminary read. COPY must choose a safe direction when ranges overlap.
6. Return failure on invalid input before any transfer. A later device failure stops the operation. A completed portion can remain changed. Do not silently replay a request on another backend. A failed COPY need not leave a prefix because it may proceed backwards. Until a public progress convention is specified, callers must treat the destination range as uncertain on transfer failure. They must not assume rollback.
7. Except for a successful MAP, on every ordinary return, including a reported error, restore the caller mapping, stack balance and borrowed switcher workspace. A public caller must receive the documented interrupt and register state. The private tests use DI, a common stack and volatile registers. They do not establish an interrupt-enabled ABI. Serialize entry and prohibit reentry and task changes while the gateway owns switcher scratch. Define safe interruption points before permitting long operations in a multitasking implementation.

### What an application sees

An editor with a 100 KiB allocation can request 400 bytes at offset 65,533 and write the edited range back. The object may be fragmented. Neither a 64 KiB logical offset boundary nor the physical placement of the bytes changes the calls. The caller supplies a local buffer that can hold the range. The private experiments used 24-bit offsets, 16-bit transfer counts and a 4 KiB client window. The public packing and eligible TPA buffers belong to Q10. In particular the 4 KiB client window does not establish arbitrary application-pointer support.

## Transfer selection

| Configuration | Selection and limits |
|---|---|
| Expanded cpmsim with no DMA extension | Approved eight-byte EXX implementation. It requires the studied expanded paging path, common write protection off, no NMI and exclusive stack use. |
| Explicitly paired expanded cpmsim DMA build | Proposed optional accelerator. Use checked record transfers for ordinary MMS I/O. Bypass staging on whole READ and WRITE records. Retain the staged algorithm for partial records. Bulk transfers require separate proof of compatible spans. |
| Expanded RC2014 RomWBW study | Approved internal, simultaneous mapping with LDIR. No cpmsim ports or ROM modification. Physical hardware and stock memory capacity remain separate qualification questions. |
| Unknown or incompatible profile | Do not probe undocumented ports or assume the expanded memory pool. Use a separately qualified compatible backend if available. Otherwise make the unsupported facility unavailable. |

Select the backend before serving requests. The tested fallback is a matched software build on a non-DMA emulator. The application clients are identical across cpmsim variants. There is no automatic selection within a single guest image. A future launcher or trusted boot descriptor must positively establish compatibility for acceleration. An absent device and a mid-operation failure have different consequences.

For an optional accelerated profile, the recommendation is no extra artificial wait by default, with guest programming cost still counted. Keep a separately labeled timing model for comparisons. The six-T-state sensitivity study is not physical throughput evidence. Neither simulated timing choice is part of the application interface.

## Limits of managed direct access

The [Q6 access experiment](../tools/studies/mmsq6/README.md) measured a genuine advantage for a raw scan of 4 KiB. It also made the second owner's data visible beyond the first object and overlaid the running client's low code and page zero. Code in common memory could restore the application page. Code executing in the displaced page could not safely continue there.

The [managed mapping experiment](../tools/studies/mmsmap/README.md) kept the active client and stack high, checked the immediate continuation and stack, and denied nested access. The client remains responsible for later references. A returned length does not hide adjacent bytes. Interrupts, pinning, abandoned mappings, ownership on task exit and public ABI still require qualification.

This is an API discipline. On these Z80 configurations a program issuing raw paging or DMA instructions can bypass the library. The test owner byte is supplied by a trusted harness. No hostile-program isolation or authenticated ownership is claimed.

## Approved independent-table records

On 25 December 2026 the owner [approved the seven-byte records](../docs/engineering/decisions/pending/2026-12-25-mms-seven-approval.md) for independent dynamic descriptor and extent tables. Each 128-byte page holds eighteen records and two spare bytes. The two tables grow and shrink independently of payloads.

| Byte offsets | Descriptor | Extent |
|---|---|---|
| 0 | Owner, zero for vacant | Valid bytes in final unit of this run, 1–128, zero for vacant |
| 1–4 | Full nonzero G32 serial | Physical start unit (1–2) and unit count (3–4) |
| 5–6 | Head extent reference | Next extent reference |

The head describes the final logical run. Earlier runs have full final units. Exact length equals 128 times the total unit count minus 128 plus the head's valid byte count. These are private records. The inline serial supersedes separate serial arrays for this design while preserving Q7.6 issuance rules. The old slot tag in extent byte six is superseded. Keep Q7.7 owner cleanup semantics. Its old implementation cannot be used verbatim. Never reinterpret a live older table. Reservation encoding, physical directory placement, caching, recovery and service integration require separate decisions.

## Earlier approved storage layout (historical)

The following addresses, packing and limits describe the predecessor and remain relevant to its existing fixtures. They do not specify the independent-table layout.

On 25 December 2026 the owner adopted the [compact descriptors and relocated data](../tools/studies/mmsspace/README.md) and subsequently approved [dynamic object descriptors](../tools/studies/mmsobjects/README.md) for ongoing MMS development. The following addresses are offsets in cpmsim bank 3 or the studied RC2014 page 60 (HBIOS bank 8Eh). They describe internal implementation state. Application code must not depend on those addresses.

| Range | Use |
|---|---|
| 0500h–07FFh | G32 serial arrays, experimental addresses pending exclusive post-boot ownership |
| 0800h–0FFFh | Service code and local state including the 128-byte STAGE at 0BA5h |
| 1000h–1EDFh | Shared space for 544 seven-byte records. Extents grow upward and descriptors grow downward. |
| 1EE0h–1EFFh | 32 bytes unassigned |
| 1F00h–1F7Fh | Full 128-byte COPY scratch record |
| 1F80h–1FFFh | 128-byte switcher shadow |

Start with 32 descriptors at 1E00h–1EDFh and space for 512 extents. Reuse holes before extending. Slot i begins at 1EE0h minus 7i. Width W is the greater of 32 and the highest occupied slot. Keep at most 544 − W extents. At W = 255 the ceiling is 289. Enforce the prospective boundary on every insertion, including temporary allocations during resize. On failure restore the prior width and undo partial inserts. Trim empty trailing slots after release without changing live indices. Treat trimmed bytes as available for extents. Slot numbers are internal and confer no authority.

Each object descriptor stores one byte packing the seven-bit owner and high reservation flag, the most significant serial byte, a two-byte internal handle and a three-byte logical length. The three lower serial bytes use separate 256-byte arrays indexed by slot. The tested low-byte CPIR search is a filter. Check all serial bytes, live state and owner before accepting a match. Preserve the private eight-byte QUERY response by explicitly clearing its last byte. Continue to serialize RESIZE and I/O because they share temporary state. The public response remains subject to Q10.

After boot handoff, establish exclusive ownership of the occupied ranges before installing the services. Clear the descriptor table and initialize the extent count before the first allocation. Retain the reservation through active mappings. Cold recovery ends the session and requires reinitialization. Keep the 32-byte gap uncommitted. The isolated implementation assumes exclusive use. Production integration must enforce it and resolve XSUB placement.

## Approved allocation and maximum inquiry

On 25 December 2026 the owner [approved Option F and MAXALLOC](../docs/engineering/decisions/pending/2026-12-25-mms-q9-alloc-max-approval.md). ALLOC normally uses first-fit. Recheck at each run boundary. When one to sixteen extent slots remain and the multi-unit remainder may be fragmented, select the largest available runs up to the remaining slot count. Stop scanning when the unvisited suffix is proven free. Preserve existing objects and skipped holes. Keep Q8 refusal and rollback semantics.

MAXALLOC is a separate read-only, on-demand service. Return the largest byte count the next ordinary ALLOC could grant to the eligible caller in the same state, accounting for metadata, available records and serial exhaustion. Simulate the same prefix and share the final selection policy. A successful zero means no positive grant is possible. The result reserves nothing and does not describe MAP or RESIZE. The [isolated implementation](../tools/studies/mmsscarce/README.md) still requires production qualification. Q10 defines the public calling convention.

## Approved Q9 reporting requirements

On 25 December 2026 the owner [approved reporting Option D](../docs/engineering/decisions/pending/2026-12-25-mms-q9-report-approval.md), the lean implementation in the [fit study](../tools/studies/mmsreport/README.md). Share validation and conversion routines. Use 20 additional call-local STAGE bytes and keep persistent state separate. Confirm exclusive access before integration.

INFO reports total managed bytes, free bytes, rounded allocated payload bytes, pool metadata bytes, reserved bytes, active object count, allocation unit size, MMS interface version, capability flags and active transfer backend identifier. Each managed byte belongs to exactly one of the four disjoint accounting categories. QUERY validates the owner and handle and reports exact logical bytes, rounded payload bytes and reservation status. Exclude private descriptor data and physical placement.

Use unsigned 32-bit byte quantities in public memory reporting, including MAXALLOC. The internal counters and managed memory ceiling remain unchanged. Q10 determines binary layout and compatibility conventions. In particular, the laboratory INFO encoded the allocation unit as a single byte. The laboratory packet lengths and field offsets do not establish the public binding.

## Approved Q9 per-owner accounting

On 25 December 2026 the owner [approved interruptible owner accounting Option D](../docs/engineering/decisions/pending/2026-12-25-mms-q9-owner-approval.md). On explicit request, compute owner totals in one serialized traversal of live descriptors and extents. Keep temporary results and no permanent per-owner counters. Prevent conflicting changes and unsafe reentry across all supported paths. Permit interrupt servicing where safe and restrict masking to necessary critical sections. Routine INFO retains its maintained pool counters.

The [BIOS and character-device subsystem](../docs/engineering/decisions/pending/2026-12-25-mms-q9-console-boundary.md) owns console reception, buffering and delivery. MMS can provide storage. The [separate handoff](../docs/engineering/BetterCPM-Banked-Console-Interrupts-Handoff.md) covers interrupt integration and qualification. The experimental vector, queue, addresses and utility entry do not define production interfaces.

## Approved Q9 service and reporting policy

On 26 December 2026 the owner [closed Q9](../docs/engineering/decisions/pending/2026-12-26-mms-q9-closure.md). All fifteen services are mandatory in MMS 1.0. They are ALLOC, FREE, READ, WRITE, COPY, FILL, RESIZE, RESERVE, TRANSFER, FREEALL, INFO, QUERY, MAXALLOC, MAP and UNMAP. Capability flags are reserved for future optional extensions. Request-specific validation still applies.

Users may inspect consumption by owner. Extend STAT MEM with MMS accounting. Offer per-owner totals and MAXALLOC as explicit detail. Keep display formatting in transient STAT.COM. The public binding and the utility implementation remain to be qualified.

## Boundaries and follow-up

| Topic | Remaining responsibility |
|---|---|
| Q7 | [Q7.1–Q7.4 approved](../docs/engineering/decisions/pending/2026-12-25-mms-q7-lifetime-approval.md). Assign OS-managed identities on demand. Reclaim by owner lifetime and preserve explicit shell state across reinvocation. [Q7.5 approved](../docs/engineering/decisions/pending/2026-12-25-mms-q75-approval.md). Each allocation has one owner. Authorized transfer ends the previous owner’s access. Keep exchange policy above MMS. [Q7.6 approved](../docs/engineering/decisions/pending/2026-12-25-mms-q76-approval.md). Issue nonzero 32-bit serials once each per installation for ALLOC, RESERVE and TRANSFER. Refuse issuance at exhaustion and keep existing objects usable. Invalidate all handles at cold reinstallation. [Q7.7 approved](../docs/engineering/decisions/pending/2026-12-25-mms-q77-approval.md). Recover controlled abandoned mappings through the resident gateway and use bulk FREEALL. [Q7.8 approved](../docs/engineering/decisions/pending/2026-12-25-mms-q78-approval.md). Leave payloads uninitialized on allocation and growth. Do not deliberately erase them on release or termination. Reuse may overwrite them immediately. |
| Q8 | [Approved](../docs/engineering/decisions/pending/2026-12-25-mms-q8-approval.md). Preserve allocations on refusal and permit release and retry. Finish valid operations on controlled exit, recover mappings, run FREEALL and flush metadata. Report uncertain destination contents after interrupted writes. Stop MMS and require cold boot on untrusted internal state. Defer transactional journaling. [Recovery tests](../tools/studies/mmsrecover/README.md) remain experimental. |
| Q9 | [Maintained counters approved](../docs/engineering/decisions/pending/2026-12-25-mms-q9-counters-approval.md) for routine INFO. Scarcity-aware ALLOC and MAXALLOC approved above. Reporting Option D, INFO and QUERY fields and 32-bit public memory quantities approved above. Owner scans, capability semantics, owner visibility and user reporting approved above. Q9 closed. |
| Q10 | Set public entry points, layouts, register and error conventions, allowed buffer addresses, progress reporting and compatibility discovery. |
| Implementation qualification | Validate arbitrary supported buffers, stack and interrupt behavior, serialization, initialization, XSUB relocation, reset handling, real hardware and packaging. |

The measured 63 KiB TPA is 0100h–FCFFh. The 512-byte constraint applies to the fixed Bank 0 slot. The service library, storage state, six-byte entry and temporary switcher overlay are accounted separately. The initial access builds displaced XSUB. [Later isolated trials](../tools/studies/mmsids/README.md) relocated XSUB and retained the 63 KiB TPA. No task switch or production integration is implied by closing the access design.
