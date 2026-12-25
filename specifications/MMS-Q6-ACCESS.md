# BetterCP/M Banked MMS · Q6 access and transfer contract

25 December 2026 · Production specification candidate · Isolated implementations only

## Disposition

Q6 asks whether an application should access an extended object through services, map its memory into the Z80 address space, or have both options. The engineering recommendation is **service access only for the first production interface**. Bank selection, temporary mappings and DMA stay inside the implementation. This proposal can proceed to Q7 without defining a public mapping lifetime.

The owner previously selected eight-byte EXX on the NMI-free cpmsim profile, mapped LDIR on the studied RomWBW RC2014 configuration and individual qualification for other platforms. Those choices stand. Optional cpmsim DMA and the remainder of this contract are proposals for approval. The studies do not install a production MMS.

## Application contract proposed for Q6

1. Identify an allocation by an opaque handle. Identify a range by a zero-based byte offset and byte count. The caller never needs an allocation-unit number, extent, bank selector, physical address, pointer into a descriptor or DMA port.
2. READ transfers object bytes to an ordinary caller buffer. WRITE transfers caller bytes to the object. COPY moves data between objects and supports overlap within one object as if the source were preserved. FILL changes only the named range. QUERY must return logical properties without leaking allocator handles or addresses. The private test descriptor must be filtered before any public binding.
3. No public MAP, UNMAP, pin, executable window, raw bank lease or asynchronous completion is defined. The existing switcher can still map system components internally. A privileged task-image transfer remains a separate OS operation.
4. Complete calls synchronously. Before changing data, check the handle, access rights, reservation state, exact logical lengths and caller buffer. Check both ends of COPY. Perform non-wrapping bounds checks using offset ≤ size and count ≤ size − offset. A validated zero count transfers nothing, including at end of object. No padding after the logical end is accessible.
5. Resolve logical ranges against current extents. Split at discontinuities and device limits. Only coalesce physical spans after proving contiguity on both sides. Partial writes must preserve neighboring bytes. A complete overwrite may skip the preliminary read. COPY must choose a safe direction when ranges overlap.
6. Return failure on invalid input before any transfer. A later device failure stops the operation. A completed portion can remain changed. Do not silently replay a request on another backend. A failed COPY need not leave a prefix because it may proceed backwards. Until a public progress convention is specified, callers must treat the destination range as uncertain on transfer failure. They must not assume rollback.
7. On every ordinary return, including a reported error, restore the caller mapping, stack balance and borrowed switcher workspace. A public caller must receive the documented interrupt and register state. The private tests use DI, a common stack and volatile registers. They do not establish an interrupt-enabled ABI. Serialize entry and prohibit reentry and task changes while the gateway owns switcher scratch. Define safe interruption points before permitting long operations in a multitasking implementation.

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

## Why defer application mapping?

The [Q6 access experiment](../tools/studies/mmsq6/README.md) measured a genuine advantage for a raw scan of 4 KiB. It also made the second owner's data visible beyond the first object and overlaid the running client's low code and page zero. Code in common memory could restore the application page. Code executing in the displaced page could not safely continue there.

A public mapping would need a guaranteed executable and stack location, rules for interrupts, OS entry and task suspension, protection of unrelated suballocations, pinning and cleanup after an abandoned mapping. A mapped bank containing another object cannot be made private by returning a shorter length. Reconsider mapping if a representative application demonstrates a material shortfall after service optimizations and a platform can satisfy those conditions.

This is an API discipline. On these Z80 configurations a program issuing raw paging or DMA instructions can bypass the library. The test owner byte is supplied by a trusted harness. No hostile-program isolation or authenticated ownership is claimed.

## Boundaries and follow-up

| Topic | Remaining responsibility |
|---|---|
| Q7 | Bind caller identity, define ownership transfer, stale-handle detection and cleanup. |
| Q8 | Define resource exhaustion, recovery and any stronger guarantees for interrupted operations. |
| Q9 | Describe reporting of available memory and selected backend. |
| Q10 | Set public entry points, layouts, register and error conventions, allowed buffer addresses, progress reporting and compatibility discovery. |
| Implementation qualification | Validate arbitrary supported buffers, stack and interrupt behavior, serialization, initialization, XSUB relocation, reset handling, real hardware and packaging. |

The measured 63 KiB TPA is 0100h–FCFFh. The 512-byte constraint applies to the fixed Bank 0 slot. The service library, storage state, six-byte entry and temporary switcher overlay are accounted separately. XSUB remains displaced in the experimental builds. No task switch or production integration is implied by closing the access design.
