# Banked 1.6 Phase C — execution and return obligations

**Make returning to a usable machine independent of returning to a particular command processor.** Use one ordered return path, with state retained by the service responsible for it. Separate application console service, execution integrity, machine recovery and session startup in source before moving their bytes.

This is a proposed architecture and migration study, commissioned by the project owner under the [Phase C programme](2026-12-31-banked16-kernel-boundary.md). It changes no product source, memory allocation, public interface or interrupt policy. The 1.5.1 association correction is a separate maintenance effort. Its eventual correction must be reconciled before an implementation experiment, not incorporated speculatively here.

## Reference and evidence limits

The source reference is released 1.5, `6398a999e5fade09dd5a44f167126935dc84f333`. The study starts at Phase C commit `90c1d1b857417790bfaaf1d4990ba46bed63d595`. The [reproduction tool](../../tools/audit16/execution/review.py) checks that every source used by this review is unchanged between those commits, applies the actual association staging patch to disposable copies, and records the source spans behind the findings. It also captures the existing module builder's generated warm path. These are source observations, not executed guest traces.

Phase C's 80 application call intervals remain inherited evidence. They excluded CCP instructions during ten sampled calls on eight profiles. They did not cover the warm return, indirect data dependencies, every extension or an interrupted restoration. No new emulator, physical hardware, timing, stack-depth, byte-saving or failure-reproduction result is claimed by this study.

Consulted the public family decision register and the Standard main, Standard 1.x and Banked main pending queues. All three pending queues contained only their placeholder at review time. Related requirements include EDR-0278, EDR-0432, EDR-0881, EDR-1103, EDR-1108 and EDR-1167. Earlier feasibility recommendations do not override those contracts.

## What the current source establishes

| Observation | Architectural implication |
|---|---|
| `gates.mac` saves application SP/IX/IY, has separate service and callback contexts, and its warm entry switches onto a private route | An ordinary service return and a nonlocal warm return are different operations. Preserve the gateway context rules; do not put either context in a shell record. |
| `launch.mac` checks size before copying and checks each record's destination; `system.mac` reads the destination back before entering the application | Execution owns the complete load and handoff contract. Preserve source checking and independent destination verification. |
| The association staging patch inserts entry after `RESTUSER` and restoration before `PDSWARM` | Association state spans application execution. Returning from the overlay entry is not retirement of the association. |
| `astub.mac` changes ACTIVE to 2 before restoration and clears it only after the call returns | There is already an attempt to retain restoration ownership across a nonlocal abort. It is not proof that each filesystem effect can safely repeat. |
| The generated module warm path revokes published access, restores monitor/device state, validates retained services and relinks before `RESUMECCP` | Study the composed path, not just the older prototype comments in `system.mac`. Registry and device recovery precede session resumption. |
| `console.mac` contains public Functions 9/10, startup, warm checks, cancellation, checksum accumulation and loader error text selection | A console assembly unit is not a coherent service boundary. Splitting it is justified even if physical addresses stay fixed. |
| `batchinput.mac` treats explicit Function 0 differently from RET/BIOS warm entry | Normalize entry into recovery without erasing exit-specific semantics. |
| The shell service keeps three frames, phase, admission/depth/sequence identity and resolved loader identity | Retain the existing bound return and stale-claim refusal. Do not replace it with a fresh PATH search or another generic identity namespace. |
| CPX staging retains profile mutation state across a callback warm abort and reconstructs executable copies later | CPX profile recovery is a package-lifecycle obligation, not an application-kernel callback on every return. |
| MMS installers replace a warm hook; both resident variants retire foreground ownership and grants | MMS cleanup is part of return ordering when active. A raw source hook alone does not describe the installed lifecycle. |

The source register and composed excerpts are in [the evidence directory](evidence/ccp16-execution-return/README.md). These observations establish dependencies and design obligations. They do not establish additional release defects.

## Ownership and lifetime

An owner is the only component that defines a record's meaning and permitted mutations. A caller may use a named operation without knowing the layout. Ownership does not imply another bank, allocation, process or message service.

| State or resource | Owner | Must survive | Retirement condition |
|---|---|---|---|
| Mapping, exchange/private stacks, suspended registers and callback nesting | Platform gateway | Every live service/callback; safe entry after nonlocal termination | Matching ordinary return, or deliberate abandonment by warm recovery |
| Public FCB/DMA translation and direct BIOS call state | Application kernel | A live public call; outstanding lower service work | Call completed or the lower service has explicitly abandoned its context |
| Current drive/user and active storage mapping | Kernel/storage | All calls and command replacement | Explicit successful service operation; never inferred from a shell mirror |
| Candidate executable extent, open loader FCB, source/readback result and entry guards | Execution | Load, validation and handoff or rejection | Handoff has ended the load, or rejection has settled borrowed resources |
| Input edit buffer, caller line address and typeahead/batch state | Console/input service | Entire buffered call, including callbacks or abort cleanup | Normal completion or explicit abandonment; typeahead/batch follow their existing lifetimes |
| Session definitions, history, environment/location snapshots and pending commands | Session | Applications and command-code replacement | Their explicit session operation; not every warm return |
| Association saved drive/user, mode, queue action and restoration progress | Session association service | Preparation through execution, file interception and restoration | Restoration has a known completed/abandoned outcome and no hook can still reference it |
| Nested-shell frames and return identity | Existing shell service, accessed through session operations | Sequential child execution, pause/wake and one-shot return | Existing exit/claim/cancel rules; preserve the three-level limit |
| ECP request/reply state, source identity, nesting and budget | Session command-source service | The corresponding resolution chain | Reply consumption, cancellation or existing editor-acquisition boundary |
| Live RSX bindings and device routes | Resident-service registry/router | Applications and warm recovery | Owner's validated publication/removal; preserve stale-gate behavior |
| Foreground MMS lifetime, mappings and grants | MMS | Application service use through teardown | Existing owner retirement and grant revocation have completed or MMS has entered its defined failure state |
| CPX profile and four mutable records | CPX manager | Destruction of executable overlays and warm callback abort | Validated profile commit/rollback or explicit removal |
| Executable shell/CPX/helper copies | Their loader | Any live entry, callback or pending return that still needs them | No future use without reconstruction; discardable bytes do not imply discardable state |

No new allocation is approved. Inventory existing fields first. A proposed runtime field must replace or justify existing state, have a bounded lifetime, and fit every applicable profile. In particular the existing gateway STATE is a call-context discriminator, not spare space for a command lifecycle enum.

## Execution and return sequence

The following states describe obligations for review. They are not a proposal to implement a scheduler, seven-state dispatcher or duplicate status byte.

```mermaid
stateDiagram-v2
    [*] --> Ready
    Ready --> Preparing: resolve and record borrowed context
    Preparing --> Loading: valid launch request
    Preparing --> Settling: preparation refused or aborted
    Loading --> Running: all checks and handoff complete
    Loading --> Settling: load refused or aborted
    Running --> Settling: RET / JP 0 / Function 0 / BIOS warm / abort
    Settling --> Resuming: machine and owner obligations settled
    Settling --> Recovery: unsafe or uncertain state
    Resuming --> Ready: source selection or prompt
    Resuming --> Preparing: valid queued or bound command
    Resuming --> Settling: nonlocal abort during reconstruction
    Recovery --> [*]: known recovery route or controlled stop
```

**Prepare.** The CCP resolves command policy and supplies an already selected candidate. Session services retain only the context they will need afterward. They must publish restoration ownership before changing a borrowed drive/user or publishing a file hook. If preparation fails halfway, the record must distinguish what was actually borrowed. Keep plain launches cheap: no association or shell service invocation merely to manufacture an empty generic continuation.

**Load and enter.** Execution borrows the loader FCB, selects the defined lookup context and performs existing size, copy and integrity checks. It must not enter a partial image. It prepares page zero, entry stack and arguments under the existing application ABI, then transfers through the platform gateway. Record the point at which each resource changes owner. Preserve the current ordering in which association activation follows successful load/close and caller-user restoration; do not activate a file interceptor around the loader's own reads by accident.

Preparation and load rejection have not entered a new foreground application. Settle only resources actually borrowed by that attempt; preserve the existing direct rejection path where it is sufficient. Do not manufacture a BIOS warm entry, retire an unrelated MMS lifetime or rebuild every resident service merely to make an early failure follow the diagram. One ordering contract can have cheap entries at the appropriate stage.

**Establish a safe return.** Every termination entry reaches the platform's known mapping and stack without relying on the application's stack, page-zero contents or a surviving CCP frame. Preserve the entry reason and its established batch/cancellation behavior. Revoke stale public grants before reconstructing or publishing service routes. Preserve the current early diagnostic console rule; a checked normal return may later reconcile the application's IOBYTE under EDR-1103. Cancellation must not obtain its route from the abandoned application.

**Settle owners.** There is one explicit ordering in the recovery path, expressed as direct named calls. First complete the installed platform/MMS teardown needed to regain normal mapping, then restore and validate the resident service path needed by cleanup. Cancel the command source when the exit requires it. Complete or unwind an active association while its code and saved state remain valid. Only then reset/reconstruct command working state and hand a settled outcome to session resumption. Each ordering edge must have a concrete dependency; optional inactive services retain fast no-op paths. The first experiment preserves existing ordering, including association restoration before PDS warm work. Any change to that ordering needs a specific coexistence test.

**Resume.** The session decides which existing source is eligible, retaining the published SUBMIT/pending/nested-shell precedence. The CCP performs syntax, search and rendering. The nested-shell service retains its bound resolved identity and one-shot claim; it does not re-enter ordinary PATH resolution as a substitute for a return. The CPX manager rolls back an interrupted reconstruction before its next permitted callback. No new line is acquired while a restoration obligation remains unsettled.

**Recover.** An invalid map, guard, identity or uncertain owner outcome takes the existing known recovery route or controlled stop. Recovery may log/report through its independent route. It must not call into suspect shell code to explain why that code is suspect. The study does not propose automatic retries forever or acceptance of partial restoration.

## Named internal contracts

These are logical operation names for the design. They assign no new BDOS selector, public ABI, jump-table slot, wire format or concrete register convention. Existing public entry addresses stay stable in the first experiment. Normal same-bank calls remain normal assembly calls; mapping changes use the existing checked gateway.

| Operation | Caller → owner | Required input and guarantee |
|---|---|---|
| `prepare-command` | CCP → session | Selected policy/context; record only applicable borrowed state before mutation. Failure retains enough ownership to unwind. |
| `load-selected` | CCP/session → execution | Valid selected file and existing argument contract. Return a bounded reason on rejection, or transfer to a fully checked image. No PATH or alias interpretation. |
| `enter-application` | Execution → platform | Valid destination, vectors, arguments and stack. Does not read private CCP records. |
| `enter-warm` | Public exit/abort → platform/recovery | Exit class; establish known mapping/stack, invalidate abandoned call contexts and retain diagnostics. No application SP prerequisite. |
| `settle-services` | Recovery → installed lifecycle owners | Existing MMS, registry and device state; produce a usable validated service path or explicit recovery failure. Never silently republish stale grants. |
| `settle-association` | Recovery → session association service | Existing active record and exit class; restore known borrowed state and settle queue action, or refuse resumption. Do not erase the record before the outcome is known. |
| `associated-file-operation` | Kernel file adapter → active association service | Existing supported interception and result semantics, reached only through a published valid hook. Preserve caller FCB, DMA and location obligations. The handler and its state remain available through the last possible call. |
| `prepare-session-resume` | Recovery → session | Machine/service obligations settled; reconstruct command workspace and apply existing cancellation semantics. No input acquisition yet. |
| `next-command` | CCP → session/source owners | Return the next eligible existing source, bounded text, or a bound shell-return request; retain current precedence, budgets and identities. |
| `ensure-command-packages` | CCP → CPX manager | Last valid profile/state; restore or roll back before callbacks. Reconstructible code is not authoritative mutable state. |
| `console-print` / `console-line` | Application adapter → console | Checked caller span and existing public register semantics; live workspace is independent of command overlays and restoration records. |

The recovery coordinator owns sequencing, not the private records. It must not parse an association queue record, edit a shell frame, walk CPX state or free MMS objects itself. Conversely, owners cannot resume the CCP from arbitrary cleanup exits. Return a bounded outcome to the coordinator. Loader failure wording moves to command rendering; a failing recovery path retains independent minimal diagnostics.

Application-service independence from the CCP does not prohibit a file adapter from using an active association handler or a resident extension. It prohibits relying on command interpretation, disposable command code or the private layout of a session record. Association policy belongs to the session; its live file adaptation is an explicitly published service obligation. Keep the existing supported hook while separating ownership. No generic callback registry is needed.

## Interrupted restoration: limits of “exactly once”

There are two different promises. Within one live machine session, a command or bound shell claim should be consumed at most once, with the existing identity checks. For filesystem publication, an interrupted operation may have changed media before control was lost. A RAM pending flag alone cannot prove whether it happened.

For each existing cleanup operation, classify the effect:

| Effect | Permitted retry rule |
|---|---|
| Set a known drive/user, reset a private DMA or revoke an already revoked grant | Repeat only after checking the underlying service's validity; document idempotence and affected state. |
| Publish/consume a bound shell return or ECP reply | Use the existing admission/depth/sequence or request-state rules. Do not clear the identity and then attempt the effect. |
| Rename/delete a staged submission queue | Reconcile the source and destination with the existing operation's rules. If the outcome cannot be established, cancel/refuse resumption and preserve a diagnostic rather than blindly repeat publication. |
| Initialize a CPX or perform its cleanup callback | Use the manager's existing pending mutation and rollback path. A generic repeated callback is not safe. |
| Retire a foreground MMS owner | Respect existing owner/grant lifetime and failure state; never free the next foreground lifetime using a stale owner. |

Do not add a general journal or promise crash/power-loss atomicity. A small service-specific progress marker is justified only if the existing state cannot distinguish a demonstrated interrupted case. Its layout and write ordering require separate qualification. The association defect and its maintenance repair do not, by themselves, establish that such a marker is needed.

## Constraints carried forward

| Constraint | Study disposition and future acceptance requirement |
|---|---|
| Three logical banks as reference; no fourth mandatory bank | No relocation/allocation here. An implementation must fit the existing system/application/services roles without borrowing firmware or RAM-disk ownership. |
| 63 KiB and 62 KiB application profiles | Preserve FD00h/F900h boundaries and full advertised application extent; no new resident continuation in the TPA. |
| Seven configured RSX admissions | No slot allocated for coordination or CPX state. Preserve optional SHLL's existing admission and all stale-gate rules. |
| Fixed MMS at most 512 bytes | No added MMS lifecycle wrapper in the fixed slot. Preserve supported services, owner teardown, optional activation and inactive profiles. |
| Public compatibility | Preserve CALL 5, direct BIOS distinctions, vectors, entry stack/tail/FCBs, IOBYTE reconciliation, and existing shell/CPX contracts and replacement behavior. |
| Storage, firmware and hardware | No cache/ownership change, no firmware patch, no new interrupt enable policy, no assumption that aliases are extra RAM. |
| Current capabilities and release scope | Keep nested shells, associations, ECP, SUBMIT/XSUB, history, stacks, CPXs, drivers, TCAP and supported CCP replacement. Reader retirement remains a separate decision. No new user feature. |
| Performance and responsiveness | Same named-call boundaries need not add bank crossings. Measure code/data, stack, dispatch cost and worst device-service gaps in the implementation; no budget relaxation inferred from this study. |
| Future FCP/task work | Ownership must be explicit enough to extend later, but do not allocate a task table, scheduler, generalized context stack or speculative multi-task API now. |

RomWBW 63K MMS+TCAP remains the limiting physical profile. Phase C's 2,972 unassigned bytes and 1,024-byte largest gap are arithmetic ceilings, not permission to place a new service. Initial separation may preserve every address and recover zero bytes. Its value must be demonstrated by dependencies removed and clearer failure containment.

## Migration and qualification gates

1. **Reconcile the control.** Keep this study on the Phase C line. Once separately qualified, identify the exact 1.5.1 control and rebase/reconcile relevant source and layout changes. Do not quietly combine earlier CRC/single-store experiments or reader retirement. Keep a source/composition manifest for each comparison.
2. **Separate source ownership at stable addresses.** Split the console bodies into application console, execution integrity, warm coordination and session startup. Keep the nine existing vectors at 4C00h and five at 1900h as compatibility veneers. Build with the existing assembler and explicit includes; do not invent another source-rewriting layer. First aim for byte-identical images; document any necessary layout-only difference before behavior changes. Keep warm-hook installation on both platforms visible in the review.
3. **Remove one actual dependency.** Replace execution's reference to private CCP error strings with an internal result and shell-owned rendering, preserving visible messages. Move checksum ownership without coupling it to the previous arithmetic/performance experiment. Ensure application print/line and the safe warm prefix do not import CCP-private symbols. Preserve the existing loader checks.
4. **Exercise the return contract.** Use the matrix below on both platforms before consolidating session state or changing placement. Any unexplained instruction, stack or timing regression blocks that change. Independent qualification remains separate from developer results.
5. **Then consolidate session ownership.** Apply the single-store candidate to prompt, definitions, aliases and import under one record contract. Review other services individually. Revisit placement only when simultaneous lifetimes and required interfaces are known.

| Scenario group | Required observation before implementation acceptance |
|---|---|
| Normal RET, JP 0, Function 0 and direct BIOS warm | Correct entry reason behavior, safe map/stacks, expected drive/user/IOBYTE, usable next command and following application. Keep Function 0 batch distinctions. |
| Maximum legal, empty, oversized and failed/truncated reads; source/copy faults | No partial entry; existing independent checks still operate; cleanup reaches a known prompt/recovery and a subsequent legal load succeeds. |
| Association modes B/C/S, short and maximum line input, file work, normal/aborted return | Workspace remains distinct from every live restoration owner; expected location, queue outcome and next source. Use the separate 1.5.1 evidence as control, not a substitute for 1.6 regression. |
| Abort during association restoration or queue publication | Observe pre/post operation and record state. Re-entry neither loses ownership nor replays an uncertain queue. Unresolvable state prevents new input. |
| Shell depth 0..3, pause/wake, one-shot claim, cancelled and stale claim | Preserve resolved identity, refusal limits, source precedence and manager removal rules. No extra admission. |
| ECP decline/handled/rewrite, malformed reply, nested budget exhaustion | Same request ownership, bounded reply and cancellation; no stale rewrite after an unrelated return. |
| CPX warm abort during initialization, malformed/missing carrier and later retry | Last valid profile/state retained; pending mutation settled before another callback; later legal command remains possible. |
| MMS inactive/active, mappings/objects/grants, nonlocal exit | Existing teardown and failure rules, no stale owner cleanup of a new lifetime, same fixed module budget. |
| Device callback or attended recovery, seven admissions, TCAP, 62K forced fallback | Valid route publication; stale gate refusal; measured stack and device-service behavior; real selector path rather than only direct 62K boot. |
| Missing/damaged shell, guard failure, failure while reconstructing shell | Known recovery or controlled stop with usable independent diagnostics; no execution of suspect shell and no repeated cold startup script. |

The eight inherited profile combinations are cpmsim and RomWBW, each with plain 63K, MMS 63K, MMS+TCAP 63K and 62K fallback. Installed hook variants, replacement CCP and forced selector paths require explicit coverage beyond merely counting those eight boots. Run failures at meaningful mutation boundaries first; instruction-level interruption sweeps belong to the subsequent implementation qualification where the actual code and interrupt model exist.

## Complexity rejected and next recommendation

Reject a universal continuation packet, new message bus, generalized cleanup registry, mandatory fourth bank, unconditional callback sweep and persistent transaction journal. None removes a demonstrated dependency more economically than named calls and existing owner records. Do not merge separate validated gateway/BIOS semantics merely because their return paths look similar.

Proceed next with the stable-address source separation in migration step 2, after reconciling the 1.5.1 control. The first review should be able to identify which imports disappeared from each owner, inspect the warm ordering in one place, and compare actual images. If it merely renames files while retaining cross-owner private references, it has not achieved the intended boundary.

[Decision candidate](decisions/pending/2026-12-31-banked16-execution-return.md) · [Source evidence and reproduction](evidence/ccp16-execution-return/README.md)
