# BetterCP/M Banked · MMS 1.0 public programming interface

**Status.** The owner approved this consolidated specification as the implementation target. The review wording and original evidence table below preserve the state at approval. See [Phase E](../src/banked/mms/README.md) for subsequent source integration and [programming notes](../docs/programmers/MMS.md) for discovery and use. Release qualification remains separate.

**Consolidated review draft · 26 December 2026 · cpmsim and RomWBW**

The review decision is whether to adopt this interface as the target for combined implementation. The document covers all ten Q10 topics. No further interface decisions are required to start that work. Release qualification is separate.

**Already agreed.** The 15 mandatory services, G32 lifetimes, accounting policy, placement of the Banked signature, direct processing, mixed widths, exact recognized lengths, 34-byte INFO, terminal RomWBW return and forwarding conventions remain in force. See [Q6 through Q9](MMS-Q6-ACCESS.md) and the [decision queue](../docs/engineering/decisions/pending/).

**For approval in this draft.** Finalize the conditional gateway, packet, preservation and placement rules below. Adopt the numeric assignments, owner permissions and recipient binding, owner report, error and interrupt contracts and SDK conventions as one set. These are implementation targets. The isolated builds do not implement the entire contract. The evidence table at the end identifies differences.

### Quick reference

Discover first. For an ordinary operation load C with 190 decimal (BEh), DE with the block address and execute CALL 0005h. Test A explicitly. Zero means success. On a successful MAP use only the returned span and release through FD00h with BC=0EBEh and DE=0000h. Never use CALL 5 while mapped.

| Profile | Fixed MMS limit | Application region | Managed pool ceiling | Allocation unit |
|---|---:|---|---:|---:|
| Both Banked targets | 512 bytes | 0100h–FCFFh, 64,512 bytes | 8 MiB | 128 bytes |

The 768-byte switcher at FD00h–FFFFh is outside the TPA. The fixed MMS limit excludes the existing OS dispatch slot, separately reserved system code and dynamically charged pool storage. Actual free memory depends on the platform and configuration. No ROM changes or task switcher are required.

## Q10.1 · Entry points

Use one BDOS service, Function 190, for all operations. Keep Function 180 for discovery. The dispatch number and all constants in this draft are proposed for reservation in the Banked interface registry. They confer no meaning on stock CP/M or Standard.

Ordinary entry follows the current page-zero chain. The terminal RomWBW exit is authorized only where the OS call has no intervening continuation. Retain the normal cpmsim return. Native NDR and optional service gates complete independently. They are not intermediate MMS stack frames. Any future internal path adding an OS caller must return to that caller normally or refuse before changing state.

## Q10.2 · Safe discovery

In the normal application view, before installing a private page-zero wrapper, perform these steps in order.

1. Call BDOS 12 and require HL=0022h. Require bytes C3h 00h FDh at 0005h–0007h.
2. Compare FFF8h–FFFBh with the literal ASCII bytes BCPB (42h 43h 50h 42h). A mismatch at either step ends discovery without an extension call.
3. Set C=180 decimal, DE=4D53h and HL=0. CALL 0005h. Require HL=4D4Dh. D is the interface major and E the minor. For 1.0 require D=1. The key is a value, never a pointer.
4. If any check fails, use an ordinary application fallback or report unavailability. Never probe by issuing a trial allocation. A wrapper that changes the vector can cause a conservative false negative. Discover before installing it or restore the original chain for discovery under its owner's control.

The marker identifies the edition. Only the keyed response identifies the installed interface. Preserve unrelated Function 180 behavior and the shared BV table. Publish availability after successful initialization. Restore BCPB on RomWBW COLD even if MMS is absent. Rediscover on each new invocation or installation. See Q10.9 for compatibility.

## Q10.3 · Calling and forwarding

Fourteen services use a writable caller block. BC's low byte selects MMS. B has no input meaning on those calls. DE addresses the first byte. All operations complete synchronously. Return status in A and defined outputs in the block. MAP additionally returns its address in DE. No register contains a second status.

UNMAP is the sole block-free operation. While mapped call the saved high gateway at FD00h directly with C=190, B=14 and DE=0. Match the live owner before release. Never dereference a request pointer for release. A rejected release keeps a valid mapping intact for retry. Restore the ordinary gateway and original mapping on success. No release is valid outside a mapping. A null DE at ordinary entry is an invalid block.

Generic transparent forwarders should restore their frames and JP to the next gateway for all MMS requests. Transparent MAP forwarding **must** preserve the original application continuation. A CALL followed by RET can hide a low return address. Interceptors may postprocess other block operations if they preserve inputs, outputs and caller state. Do not read a selector through an unchecked pointer. UNMAP bypasses page-zero interceptors. A wrapper that consumes a mapping itself must release it before resuming low code and cannot then return that mapping as live.

## Q10.4 · Request blocks

Offsets, lengths and selectors in the tables are decimal. Quantities are unsigned and multibyte fields are little-endian. The notation `name@offset:width` gives a byte offset and byte count. A handle occupies four opaque bytes. Its numeric value conveys neither address nor authority.

Byte 0 is the exact total size including header and scratch. Byte 1 is the operation. Check the two-byte header span before reading it, then the selector, recognized length and complete span before reading the body. Reject an unknown length even if longer. Do not infer format from trailing data. The two INFO forms are distinguished by exact total size.

| Selector | Operation | Bytes | Inputs after header | Outputs on success |
|---:|---|---:|---|---|
| 0 | ALLOC | 10 | size@2:4 | handle@6:4 |
| 1 | FREE | 6 | handle@2:4 | — |
| 2 | READ | 192 | handle@2:4 offset@6:4 count@10:2 buffer@12:2 | buffer contents |
| 3 | WRITE | 192 | handle@2:4 offset@6:4 count@10:2 buffer@12:2 | — |
| 4 | FILL | 15 | handle@2:4 offset@6:4 count@10:4 value@14:1 | — |
| 5 | COPY | 22 | source@2:4 destination@6:4 sourceOffset@10:4 destinationOffset@14:4 count@18:4 | — |
| 6 | QUERY | 15 | handle@2:4 | logical@6:4 rounded@10:4 reserved@14:1 |
| 7 | RESIZE | 10 | handle@2:4 size@6:4 | — |
| 8 | RESERVE | 10 | size@2:4 | handle@6:4 |
| 9 | TRANSFER | 11 | handle@2:4 recipient@6:1 | newHandle@7:4 |
| 10 | INFO | 34 | — | See basic INFO |
| 10 | INFO | 4 | reportBuffer@2:2 | owner table in reportBuffer |
| 11 | FREEALL | 2 | — | — |
| 12 | MAXALLOC | 6 | — | maximum@2:4 |
| 13 | MAP | 14 | handle@2:4 offset@6:4 count@10:2 | address@12:2 and DE |
| 14 | UNMAP | 0 | High gateway only | — |

READ and WRITE bytes 14–63 are reserved. Callers should zero them for portability. Version 1.0 ignores and preserves them. Bytes 64–191 are writable scratch, with no initialization requirement. Even short transfers require the full block. No other operation owns scratch in its request.

Preserve header, inputs and reserved bytes on every normal return. On success write all defined results. On failure preserve those result bytes too. Scratch may change once a valid READ or WRITE block is accepted. Do not modify malformed blocks. Check A before using outputs, even when they still look valid. Caller-owned payloads and the separate accounting table follow Q10.7. Direct processing defers publication until fallible work finishes. No general result-staging buffer is required.

### Service behavior

- **ALLOC and RESERVE** require a positive size. Grant in full or refuse. Charge the size rounded up to 128 bytes. Only the logical bytes may be accessed. RESERVE holds capacity without payload access, bank alignment or a promise of contiguity. It is separate from internal boot reservations. Never assume new or freed data is zero.
- **FREE and FREEALL** release an owned object or reservation, or all of the effective owner's objects and reservations respectively. An empty FREEALL succeeds. A second FREE on the same handle fails. Neither operation wipes data.
- **READ and WRITE** move exactly count bytes from object to local buffer or from local buffer to object respectively. **FILL** writes the low eight-bit value supplied. **COPY** validates both objects and ranges first. Overlap has original-source semantics, including when copying backward.
- **QUERY** reports exact length, rounded charge and a reservation byte of 0 or 1. **RESIZE** requires a positive new size and an ordinary object. Preserve the handle and the shorter prefix. Growth is uninitialized. Equal size succeeds unchanged. A normal refusal retains the original object. Temporary storage may be needed.
- **TRANSFER** changes ownership of an ordinary object, issuing a fresh handle and invalidating the old one. Q10.8 defines the recipient. Held reservations cannot be transferred in this public interface. Their owner releases them explicitly. This follows the later independent-table path. An earlier private activation experiment is not a public promise.
- **MAXALLOC** gives the largest logical ALLOC grant for the eligible caller in the same state, including metadata, serial and extent limits. Successful zero is valid. It neither holds space nor predicts RESIZE or MAP.
- **MAP** requires a positive count in one extent and one physical mapping page. Reject a span that would require splitting. Return exactly the requested view. No implicit copy, pin beyond release or additional accessible bytes. See Q10.5 for caller obligations.

For each object range require offset ≤ logical length and count ≤ logical length minus offset. Never wrap or truncate. READ, WRITE, COPY and FILL accept zero count at any valid offset including the end after normal handle and permission validation. A zero-length READ or WRITE still supplies a valid TPA address, touches no payload and needs no nonempty span check. Zero size for ALLOC, RESERVE or RESIZE and zero count for MAP are errors.

### Basic INFO

| Offset | Bytes | Value |
|---:|---:|---|
| 2 | 2 | Interface version, 0100h for 1.0, minor first |
| 4 | 2 | Optional extension flags, zero for this release |
| 6 | 2 | Live objects including reservations |
| 8 | 1 | Transfer backend, 0 unspecified, 1 cpmsim EXX, 2 RomWBW mapped LDIR, 3 cpmsim DMA when separately qualified |
| 9 | 1 | Allocation unit in bytes, 128 |
| 10 | 4 | Managed bytes |
| 14 | 4 | Free bytes |
| 18 | 4 | Dynamic and fixed pool metadata bytes |
| 22 | 4 | Pinned MMS service bytes in the pool |
| 26 | 4 | Rounded RESERVE charges |
| 30 | 4 | Other rounded payload charges |

Managed equals the sum of the five following charges. Count every byte once. Exclude external fixed code and firmware outside the managed pool. Basic INFO uses maintained counters. No optional flag gates a mandatory service.

### Owner INFO

The four-byte form points to exactly 1,536 writable bytes of caller storage. Use 128 rows of 12 bytes. Row zero is zero. Rows 1–127 are session-local accounting labels, meaningful only for this snapshot. Empty rows are zero. At each row start store ordinary count at +0 (2), rounded ordinary bytes at +2 (4), reservation count at +6 (2) and rounded reserved bytes at +8 (4). No label authorizes a transfer.

Use a single serialized, interruptible traversal on demand. Temporary accumulation may use caller storage. No permanent per-owner counters. On success the sums match the live count and respective basic INFO charges in the same state. Shared metadata and pinned service bytes belong only to basic INFO. On failure disregard the whole report. STAT MEM requests details explicitly and formats them in transient memory. This public 32-bit byte format replaces the 1,024-byte private unit-count fixture.

## Q10.5 · Placement, transfers and mapping

| Item | Permitted memory, inclusive |
|---|---|
| Ordinary request and owner report | Entire span in 9000h–FCFFh, any byte alignment |
| 192-byte READ or WRITE block | Start 9000h–FC40h |
| 1,536-byte owner report | Start 9000h–F700h |
| READ or WRITE payload | Entire nonempty span in 0100h–FCFFh |
| Ordinary stack | Anywhere in the TPA with a valid return word and room for live frames and growth |
| MAP and UNMAP | Entry SP after CALL 9100h–FCFEh, continuation 9000h–FCFFh |

Use nonwrapping span arithmetic. Do not overlap any nonempty payload or report with its request, including scratch. Reject detectable invalid ranges and overlaps before moving data. The caller must keep the block, live stack, code and writable destinations disjoint, provide adequate stack growth and retain exclusive use of all participating memory until return. The OS cannot identify arbitrary live application data. A payload may cross a hardware boundary. Choose the transfer backend internally.

The mapped stack rule corresponds to pre-CALL SP 9102h–FD00h. The 256-byte lower margin is a portability rule, not a bound on application recursion. Keep all live code, data, stack and subsequent continuations in the visible high region until release, apart from references within the granted span. Do not infer access to neighboring bytes. Treat the address as borrowed. Ordinary stores take effect directly. Only the matching owner may UNMAP. The address expires immediately on release or controlled teardown.

One mapping may be outstanding system-wide. Do not issue BDOS, BIOS, shell, RSX, discovery or other MMS calls while mapped. Only the direct release gateway and controlled OS recovery are valid. Page zero may be absent. Unsuccessful release does not authorize a low return. Remain high and correct the release request or use the platform's controlled recovery. Restore abandoned mappings on a trusted stack before reclaiming the owner. Keep mapping intervals short.

## Q10.6 · Registers and interrupt conventions

| State | Contract on a normal return, including failure |
|---|---|
| A | Status. Use OR A or an explicit comparison |
| F, BC, HL, alternate AF/BC/DE/HL and R | Volatile. No carry or zero flag contract |
| DE | Volatile except for the address on successful MAP |
| IX, IY, SP | Preserve IX and IY. Balance the application stack exactly |
| I and interrupt mode | Restore I and the platform's standard IM 1 configuration |
| Maskable interrupts | Restore the entry enable state for ordinary calls. Successful MAP returns masked. Successful UNMAP restores the state saved at MAP. Failed release remains masked |
| Bank selection and gateway | Restore the ordinary application view except during a successful live mapping |

The supported entry environment uses the OS interrupt configuration. No custom interrupt mode, private vector arrangement or NMI service is promised. Calling MMS permits the OS to service approved interrupts on safe internal paths even if the caller entered with DI. Do not depend on uninterrupted execution across a call. Do not enable interrupts manually while mapped. The return-state rule is a **new integration requirement**. A caller must not depend on it in the isolated fixtures.

Serialize entry before borrowing any stack or registers. Do not queue a second request. Reject a reentry reaching a valid busy gateway without touching the active workspace. Interrupt handlers must never call MMS. The OS owns routing, console buffering and restoration. It may interrupt long transfers and accounting only where live stacks, code, mappings and serial state are safe. No nested maskable handlers. Keep the agreed 22-byte validation stack, 48-byte common service stack and 16-byte maximum interrupted-stack charge including the CPU return word. Account separately for any private handler stack.

The dedicated RC path measured 205 T to the enabled fetch and 209 T through the EI delay in the tested handoff. These are regression references, not maximum latency for an entire service. The tested A2h page selection must never become an application requirement.

## Q10.7 · Status and progress

The following byte assignments are proposed for 1.0. Test zero first. Treat any unfamiliar nonzero value as failure without inferring retry safety.

| A (hex) | Symbol | Meaning and caller action |
|---|---|---|
| 00 | OK | All defined results are valid |
| 01 | BADOP | Unknown selector or unsupported form of entry |
| 02 | BADLEN | Unrecognized block length for this selector |
| 03 | ADDRESS | Invalid span, unsafe placement or prohibited overlap |
| 04 | RANGE | Invalid size, offset or count |
| 05 | HANDLE | Null, stale, unknown or foreign handle |
| 06 | DENIED | Operation or recipient not authorized |
| 07 | STATE | Wrong object kind, no mapping to release or invalid release arguments |
| 08 | BUSY | Service in use or another live mapping prevents entry |
| 09 | SPACE | Insufficient pool, records, temporary space or owner slots |
| 0A | SERIAL | No new G32 serial remains in this installation |
| 0B | FRAGMENT | Valid MAP span cannot be exposed contiguously |
| 0C | IO | Payload transfer failed. The requested destination may have changed |
| 0D | FAULT | Internal integrity uncertain. Stop MMS use and cold boot |
| FF | FAILED | Unclassified or legacy gateway refusal. No specific recovery implied |

Determine whether the entry can run before dereferencing a block. Faulted or busy state takes priority. During a mapping only accept the release convention. Reject a wrong owner with DENIED and malformed release arguments with STATE. Otherwise check header address, operation, length, complete block address, authority, handles, object state and ranges before mutation. When several arguments are wrong, callers must fix all of them. No promise depends on which invalid handle or endpoint was checked first.

Normal validation or resource refusal leaves existing objects intact. On late READ, WRITE, FILL or COPY failure treat the whole requested destination as uncertain. A backward COPY may have changed its suffix first. No progress counter, implicit retry or transactional guarantee. Do not replay an overlapping COPY from a possibly modified source. For RESIZE keep the original until replacement is complete. A recoverable failure discards the replacement. If integrity cannot be established, report FAULT instead.

Latch a metadata or integrity fault before issuing success or publishing results. Refuse subsequent public work including INFO until cold reinitialization. Do not claim successful cleanup when descriptor or extent state is uncertain. If safe return is impossible, use OS cold recovery. Controlled termination completes a valid operation, restores a live mapping, reclaims the exiting owner and flushes dirty metadata before warm reentry. A nonreturning abort cannot guarantee caller-visible outputs.

## Q10.8 · Ownership, permissions and lifetime

Use the OS execution context to determine the effective owner. Never read identity or privilege from a caller-writable session byte. Allocate distinct internal identities on demand for application invocations, logical shell state and system facilities. Retain an identity until that lifetime ends even if it temporarily has no objects. A helper working on behalf of an application ordinarily uses the application's owner. Enter separate retained or system contexts only through an authorized OS path.

| Operation class | Authority |
|---|---|
| Basic INFO, owner INFO, MAXALLOC | All callers may inspect accounting. Reports confer no data access |
| ALLOC, RESERVE | Charge only the effective owner. A reservation is an ordinary pool charge, not a physical bank claim |
| FREE, QUERY | Require an owned object or reservation |
| READ, WRITE, COPY, FILL, RESIZE, MAP | Require ordinary owned objects, including both COPY endpoints |
| TRANSFER | Require an owned ordinary object and an OS-authorized live recipient |
| FREEALL | Effective owner only. Other-owner cleanup is a private OS operation |
| UNMAP | Require the active mapping's effective owner |

Use G32 serials 1 through FFFFFFFFh once per installation. Zero is invalid. Check every byte, liveness and ownership. ALLOC, RESERVE and successful TRANSFER issue fresh handles. Never wrap or recycle a serial in one installation. Exhaustion leaves release and operations needing no new serial available. A temporary replacement that requires issuance can also encounter exhaustion. A handle is not valid across cold installation boundaries. The same four bytes can recur in another installation.

The one-byte TRANSFER recipient is a caller-scoped OS grant, not a raw owner ID. Zero is invalid. Issue values 1–255 on demand through the trusted shell or OS launch context. No public MMS service can mint one. Bind it to the sender and a specific live recipient lifetime before exposing it. A grant can serve multiple transfers to that same recipient. Revoke on either lifetime ending and never rebind the value within the sender's lifetime. Reject expired, unknown, self or unauthorized destinations without changing ownership. If no grant is supplied, TRANSFER is unavailable to that caller with DENIED. No implicit grant follows from an accounting label.

Publish the new handle only after committing the ownership change. The sender can convey the returned bytes to the recipient through their agreed exchange channel but can no longer use either handle. Recipient notification, clipboard naming and shared writable access are outside MMS. Do not destroy surviving shell state during warm boot. Do not deliberately erase released payloads. This is cooperative single-user resource management, not hardware isolation.

## Q10.9 · Versioning and compatibility

MMS interface 1.0 is independent of the OS release, subsystem implementation revision and SDK release. Discovery DE and the INFO word must agree. Clients require the major they implement and a minor at least as high as their minimum. Ignore unknown optional flag bits and backend codes. A later minor must preserve earlier selectors, statuses, old layouts and their meaning. Add a new layout only by recognizing another exact length. Breaking changes require another major. Never infer service availability from RAM size, the edition marker alone or a backend number.

Retain the old operating environment if discovery fails. Applications requiring MMS should explain the requirement and exit normally. Utilities with a conventional mode may use it. Do not claim compatibility with arbitrary page-zero patchers. Discovery can conservatively decline to probe. Publish neither test firmware addresses nor internal table positions as interfaces. Recheck numeric conflicts before distribution. Existing experimental programs must rebuild against the final header.

## Q10.10 · Programming libraries and developer support

Make the byte layout authoritative. Ship one versioned definition of constants and offsets, an assembly include, a small optional caller-linked assembly library and a portable C header with explicit byte packers. Generate or compare the bindings against the same layout table. No resident language runtime or compiler-specific structure packing. A binding must supply discovery, explicit status checks, all 15 operations and a high-memory mapping example. Preserve any additional registers required by the host compiler.

Use caller-provided storage. A C binding must support a 16-bit int, encode long quantities in exactly four bytes and verify the size of pointers converted to 16-bit TPA addresses. Treat handles as four bytes. Never return a mapped pointer through a wrapper that resumes low code. Offer a high-memory callback that releases before returning to low code, or require a fully visible caller. Do not silently substitute a RAM copy for MAP.

The following Z80 example is a complete transient. Its private example stack and INFO block occupy application memory only. It prints free bytes in hexadecimal after a successful INFO. It uses A000h–A021h for the block and reads the four-byte total beginning at offset 14.

```asm
        ASEG
        ORG 0100H
        LD SP,STACK
        LD C,12
        CALL 5
        LD DE,0022H
        OR A
        SBC HL,DE
        JP NZ,ABSENT
        LD HL,5
        LD DE,VECTOR
        LD B,3
        CALL MATCH
        JP NZ,ABSENT
        LD HL,0FFF8H
        LD DE,MARKER
        LD B,4
        CALL MATCH
        JP NZ,ABSENT
        LD C,180
        LD DE,04D53H
        LD HL,0
        CALL 5
        LD BC,04D4DH
        OR A
        SBC HL,BC
        JP NZ,ABSENT
        LD A,D
        CP 1
        JP NZ,ABSENT
        LD HL,00A22H
        LD (0A000H),HL
        LD DE,0A000H
        LD C,190
        CALL 5
        OR A
        JR NZ,FAILED
        LD HL,0A011H
        LD DE,DIGITS
        LD B,4
NEXT:   LD A,(HL)
        RRCA
        RRCA
        RRCA
        RRCA
        CALL HEX
        LD A,(HL)
        CALL HEX
        DEC HL
        DJNZ NEXT
        LD DE,GOOD
        JR PRINT
ABSENT: LD DE,NONE
        JR PRINT
FAILED: LD DE,BAD
PRINT:  LD C,9
        CALL 5
        JP 0
HEX:    AND 15
        ADD A,48
        CP 58
        JR C,STORE
        ADD A,7
STORE:  LD (DE),A
        INC DE
        RET
GOOD:   DB 'Free bytes '
DIGITS: DB '00000000h',13,10,'$'
NONE:   DB 'MMS unavailable',13,10,'$'
BAD:    DB 'INFO failed',13,10,'$'
MATCH:  LD A,(DE)
        CP (HL)
        RET NZ
        INC HL
        INC DE
        DJNZ MATCH
        RET
VECTOR: DB 0C3H,0,0FDH
MARKER: DB 'BCPB'
        DS 128,0
STACK:
        END
```

## Evidence and release boundary

The proposed interface is complete for review. Adoption sets a target for the combined build. It does not certify the current isolated implementations or authorize publication as MMS 1.0.

| Area | Evidence already obtained | Required before release |
|---|---|---|
| Discovery and example | [Signature](../tools/studies/mmssig), [compatibility](../tools/studies/mmssafe) and [draft example run](../tools/studies/mmsq10). Both profiles reported unavailable before installation and 8,372,864 free bytes afterward using a test owner | Replace the writable identity fixture with real OS attribution. Repeat discovery, key mismatch, old OS, COLD and successful INFO without a launcher |
| Blocks and reports | [Direct decoder](../tools/studies/mmsdirect), [34-byte INFO](../tools/studies/mmsinfo), [owner scan](../tools/studies/mmsowners). All 14 primary lengths matched the assembled tables | Implement the four-byte INFO variant and 32-bit report rows. Compare totals, empty and maximum rows, interrupted scans and damaged destinations. Exercise exactly fitting and one-byte overrunning spans |
| Authority | [Ownership policy](../docs/engineering/decisions/pending/2026-12-25-mms-q7-lifetime-approval.md) and [G32](../docs/engineering/decisions/pending/2026-12-25-mms-q76-approval.md) | Integrate grants and OS owner lifetimes. Test stale grants, exhausted names, wrong owner, shell teardown, retained state, reservations and G32 exhaustion. Budget registry storage explicitly |
| Data and faults | [Wide counts](../tools/studies/mmscounts), [buffers](../tools/studies/mmsbuffers), [preservation](../tools/studies/mmspreserve) | Implement distinct status codes. Repeat all success and refusal paths, partial backward copies, metadata faults, latched refusal, clean restart and zero-length endpoints |
| Stack, interrupts and extensions | [Stack sweep](../tools/studies/mmsstack), [handler budget](../tools/studies/mmsirqstack), [dispatch routes](../tools/studies/mmsirqroutes) | Verify IM 1 and enable-state round trips on both entry states, including failures and mapping. Remove the test-page trigger, check production interrupt sources, queue handoff, nested refusal, stack guards and RSX paths |
| Budget and tools | The paired example builds retained 512 fixed bytes on cpmsim and 506 on RomWBW, two full TPA probes each and the 205 T RC handoff | Link all features together, remeasure fixed, pinned and temporary storage, test every binding and repeat on target hardware. No release claim follows from the emulator budget |

The first example run with the unmodified client returned an INFO failure on both study builds. The test-only launcher supplies the prior private identity byte. Applications must never copy that workaround. The measured free count is a fixture value, not a minimum or a MAXALLOC result.

### Review records

[Binding](../docs/engineering/decisions/pending/2026-12-26-mms-q10-binding.md) · [Placement](../docs/engineering/decisions/pending/2026-12-26-mms-q10-placement.md) · [Interrupts](../docs/engineering/decisions/pending/2026-12-26-mms-q10-irq-contract.md) · [Failures](../docs/engineering/decisions/pending/2026-12-26-mms-q10-failure.md) · [Authority](../docs/engineering/decisions/pending/2026-12-26-mms-q10-authority.md) · [Reporting](../docs/engineering/decisions/pending/2026-12-26-mms-q10-detail.md) · [SDK](../docs/engineering/decisions/pending/2026-12-26-mms-q10-sdk.md)
