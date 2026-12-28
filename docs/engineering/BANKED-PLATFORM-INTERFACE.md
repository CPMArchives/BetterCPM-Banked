# BetterCP/M Banked Platform Interface

## Q1. How should a port describe memory?

Discussion draft, 28 December 2026. The owner conditionally accepted Q1 option E with option A as shorthand for conventional machines, subject to feasibility. Q1.1 remains open. This draft defines concepts without freezing a file format, assembler syntax or runtime ABI.

A port should be able to change where memory appears and how the CPU reaches it without rewriting the allocator, command processor or application interface. A machine can be described even if no safe Banked configuration is yet known for it.

### Alternatives

| Approach | Benefit | Cost or counterexample |
|---|---|---|
| A. Bank size, count, selector and common boundary | Small, easy to inspect, sufficient for simple uniform banks | Cannot describe RomWBW's changing upper page or Cromemco's replicated gateway by itself |
| B. Fixed-size page maps for each role | Explicit aliases and composite mappings. Easy to compare views | A 48 KiB selection can look like three independent 16 KiB choices. Subpage overlays and asymmetric reads and writes need exceptions |
| C. Platform-specific assembly routines only | Maximum control of timing, firmware and unusual selectors | Capacity, ownership, visibility and lifetimes remain implicit. Tools and tests must rediscover them |
| D. General runtime memory descriptors and interpreter | One image can adapt to several boards and changing resources | Adds lookup, storage and validation costs. Access to the descriptors during a switch is itself a mapping problem |
| E. Build-time range descriptions, native transitions and bounded boot discovery | Shared validation and accounting, direct switching and room for firmware probes | Requires build tooling, separate profiles and evidence that the native routines implement the declarations |

### Conditionally accepted model E

Keep four questions separate.

1. **Physical resources.** Identify each RAM or ROM store once, with its extent and any firmware or device exclusions. Opaque firmware bank identifiers can be resolved at boot. Distinguish installed, unknown, unavailable and claimable memory. A selector value is not a physical address.
2. **Address views.** A named view describes what the CPU sees for one role and phase. Map half-open ranges within [0000h,10000h) to a store plus offset, a device or a hole. Distinguish instruction fetch, read and write when they differ. Declare coupled windows, overlays and any write broadcast. A view is an address map, not necessarily a hardware bank.
3. **Ownership and lifetime.** Record which ranges are reserved, by whom, for which phases and under what release condition. Physical aliases share a reservation. Replicas consume separate storage. A loader region becomes reusable only after its last live reference, including recovery. An MMS allocation unit remains 128 bytes regardless of switch size.
4. **Transitions.** Native code implements each required change of view. Describe which windows change together, the next instruction fetch, live stack, return state, interrupt policy, DMA visibility and restoration mechanism. A platform can use selector readback, firmware state, a maintained shadow or a known return path. State the preconditions for nested entry and failure. No runtime graph traversal is implied.

Use compact shorthand for simple split machines. Expand it to the same model for validation. Generate only the constants and code needed by a particular build. At boot, resolve declared variables such as available banks and firmware ownership. Refuse unverified resources. A 62 KiB fallback needs a validated mapping of its own.

### Four discriminating examples

| Machine | Physical identity and visibility | Consequence for a port |
|---|---|---|
| cpmsim linear | At 63 KiB, 16 private 36 KiB ranges and one shared 28 KiB range in the MMS configuration. At 62 KiB the split moves to 8000h | Capacity depends on the configured split. MMS uses only 32 KiB per selected pool bank |
| IMSAI | Eight 48 KiB banks and one shared 16 KiB region after releasing the ROM | The complete low 48 KiB changes together. The verified FIF transfer at BFC0h crosses into shared RAM |
| RomWBW RCZ80_std | 63 KiB relative page views are system [0,1,6,7], application [2,3,6,5], services [4,7,6,7] | Page 7 is visible twice in services. Count it once. The application top page differs from the firmware view |
| Cromemco Z-1 | The tested emulator switches all 64 KiB. Gateway copies at FD00h have distinct physical identities | Replication supplies instruction continuity. It does not establish a shared stack. Installation broadcast is a separate write mode |

For example, the IMSAI application view after overlay release could bind [0000h,C000h) to an application bank and [C000h,10000h) to shared RAM. At 63 KiB the TPA spans [0100h,FD00h), crossing that boundary. The upper 768 bytes remain outside the TPA. At 62 KiB the exclusive end is F900h. This example assigns no production bank numbers.

A decisive test for any proposed mapping is to stop immediately after the selector instruction. Which physical byte does the CPU fetch next? Where will the next push write? Which memory does a pending device transfer reach? Identical instruction bytes alone answer only the first question.

### Acceptance criteria for the first experiment

- Model the four examples and both TPA boundaries. Mark hypothetical layouts as unqualified. Reject overlapping mappings without explicit priority, out-of-range offsets, impossible combinations of coupled windows, double allocation through aliases and use of firmware memory before a claim.
- Test deliberately broken transitions, including a missing gateway replica, a stack in a disappearing bank and a DMA request that changes owners at a boundary. Validate the declarations statically where possible. Confirm actual hardware behavior separately with emulator probes.
- Regenerate existing bindings and compare unchanged cpmsim and RomWBW components byte for byte. Record differences and inspect the assembled results. Keep the fixed MMS component including scratch at or below 512 bytes. Account separately for common workspace, replicated code, banked services and boot-only storage.
- Retain 64,512 usable bytes and a separately checked 63,488-byte fallback. The existing fallback uses the ordinary core. Do not infer active MMS there.
- Evaluate portability by listing every shared-source edit required for a new machine. Require a reason for each. A new physical selector or geometry should normally affect only the platform description, native routines and tests.

### Evidence and open questions

The [three-platform audit](BANKED-PORTABILITY-AUDIT.md) distinguishes complete system runs from isolated probes. [Cromemco PR 110](https://github.com/CPMArchives/BetterCPM-Banked/pull/110) supplies the full-map counterexample. Neither new port has demonstrated a complete OS boot in this evidence. Q1 leaves the concrete notation, boot-time fields, minimum execution guarantees and transition calling convention open.

## Q1.1. How should we identify physical memory?

Open proposal. A physical address in this specification identifies storage even while that storage is invisible to the CPU. It need not be a number the Z80 can put on its address bus. The test for identity is whether two references name the same stored byte.

| Option | Representation | Advantage | Limitation |
|---|---|---|---|
| A | Bank number and offset | Natural on IMSAI and Cromemco | Numbers may designate views, shared bytes or firmware handles. A single bank size cannot cover every resource |
| B | Linear physical byte address | Straightforward range arithmetic, sorting and overlap tests | Requires artificial bases for unrelated stores. Consecutive addresses can imply a transfer path that does not exist |
| C | Fixed physical frame number and offset | Compact indices and simple bitmaps for uniform hardware | Frame size creates rounding or table costs. A frame is not necessarily selectable or independently ownable |
| D | Opaque firmware or driver handle with access routines | Supports hardware whose layout is hidden or discovered late | Equality, overlaps and available capacity require explicit guarantees from the provider |
| E | Named storage resources with byte ranges, optional repeated members and native bindings | Preserves identity across views and permits byte-exact accounting on unlike devices | Needs validation and an explicit declaration of aliases or uncertainty |

### Proposal E

Identify a physical span by (resource, member, offset, length). The member defaults to zero for a single store. A resource names distinct backing storage, not a CPU address, owner or register value. Each member has a byte length. A family groups identical members for brevity. A single device can instead be one store with several ranges. Do not register the same bytes under both descriptions.

Use half-open byte intervals. Require nonnegative offsets, positive lengths and an end within the member. Check arithmetic before target encoding. A full 64 KiB member has length 65536, which cannot be stored as an ordinary unsigned 16-bit count. These are build-time semantics, not a proposed four-field resident structure.

- Identify RAM, ROM and device interfaces separately. Holes belong to views. A ROM overlay can obscure underlying RAM without removing it from inventory. Memory-mapped devices do not add to RAM capacity.
- A declaration can give a fixed geometry or a bounded boot-time source. Distinguish known installed capacity from identified ranges. A firmware-reported total can be known even when individual ranges are opaque. Do not add that total to its own subdivisions.
- Map aliases to the same resource and offsets. Replicated code occupies different resources or members. If distinctness cannot be established, leave the disputed bytes unavailable to allocation. An opaque provider can supply an identity or guarantee an exclusive extent without revealing physical wiring.
- Keep selector encodings and CPU windows in the platform binding. Keep changing ownership in Q1.3. Preserve EDR-1027. A confirmed RAM extent does not itself authorize MMS to claim it.
- The hardware selection granularity, MMS 128-byte allocation unit and byte-range description serve different purposes. Preserve all bytes in inventory even when alignment prevents allocating some of them.

### Paper examples and expected checks

| Profile | Inventory represented once | Discriminating check |
|---|---|---|
| cpmsim enabled 63K | 16 × 36 KiB private plus one 28 KiB common store | 604 KiB configured, 128 KiB managed. Changing the split requires recomputing the configured model |
| IMSAI | 8 × 48 KiB private plus one 16 KiB common store | 400 KiB. A 128-byte transfer beginning at BFC0h spans 64 private and 64 shared bytes |
| RomWBW RCZ80_std | 512 KiB total. 16 × 32 KiB firmware banks and 32 × 16 KiB physical pages describe the same capacity | Do not add the two inventories. Count services page 7 once. Verify the page binding separately. MD0 ownership remains conditional |
| Cromemco Z-1 emulator | 7 × 64 KiB distinct members | 448 KiB. A replica of N bytes in each of seven banks costs 7N physical bytes |

For a conventional machine, generate private members and one common resource from Q1 shorthand. Zero common bytes means omit that resource. Do not infer a safe gateway from the geometry. For IMSAI, bank 3 at BFFFh becomes (private, 3, 49151, 1). The next byte at C000h becomes (common, 0, 0, 1) for every bank. Those CPU-to-resource translations belong to Q1.2.

Before acceptance, exercise alias collisions, duplicate provider identities, absent banks, overlays, non-contiguous identifiers, 65536-byte lengths and unaligned exclusions. Then compare generated bindings, original binaries and measured budgets under Q1. No schema, resident table or new production map is approved here.
