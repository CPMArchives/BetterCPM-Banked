# BetterCP/M Banked Platform Interface

## Q1. How should a port describe memory?

Discussion draft, 28 December 2026. The owner authorized the specification effort. The representation, bindings and acceptance tests below are proposals. This draft defines concepts without freezing a file format, assembler syntax or runtime ABI.

A port should be able to change where memory appears and how the CPU reaches it without rewriting the allocator, command processor or application interface. A machine can be described even if no safe Banked configuration is yet known for it.

### Alternatives

| Approach | Benefit | Cost or counterexample |
|---|---|---|
| A. Bank size, count, selector and common boundary | Small, easy to inspect, sufficient for simple uniform banks | Cannot describe RomWBW's changing upper page or Cromemco's replicated gateway by itself |
| B. Fixed-size page maps for each role | Explicit aliases and composite mappings. Easy to compare views | A 48 KiB selection can look like three independent 16 KiB choices. Subpage overlays and asymmetric reads and writes need exceptions |
| C. Platform-specific assembly routines only | Maximum control of timing, firmware and unusual selectors | Capacity, ownership, visibility and lifetimes remain implicit. Tools and tests must rediscover them |
| D. General runtime memory descriptors and interpreter | One image can adapt to several boards and changing resources | Adds lookup, storage and validation costs. Access to the descriptors during a switch is itself a mapping problem |
| E. Build-time range descriptions, native transitions and bounded boot discovery | Shared validation and accounting, direct switching and room for firmware probes | Requires build tooling, separate profiles and evidence that the native routines implement the declarations |

### Recommended model E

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
