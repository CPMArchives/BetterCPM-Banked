# Native nested shells • proposed interface for review

25 December 2026 • Banked • design study only

The [native experiment](https://github.com/CPMArchives/BetterCPM-Banked/tree/85147c69d8dbb9a1a555987d4618a7151d641c7b/docs/engineering/evidence/2026-12-25-native-shells) demonstrated two fixed shell names on both emulators at 62 and 63 KiB. This proposal replaces the name table with registration. It has ten host-model tests. It has no assembled implementation or measured TPA result of its own.

## What the user sees

A user starts MENU. MENU selects FILES. FILES runs an ordinary COM. When it finishes, FILES reopens with the same selection. Exiting FILES restores MENU. Exiting MENU returns to the prompt. A shell can also offer a temporary trip to the prompt while retaining its place. A separate resume command would return to it. Emergency escape abandons every level.

The same executable may appear at multiple levels. A new instance starts fresh. A returning instance receives its own saved bytes. A shell must arrange its next action before terminating. No private application stack, register image or task switch survives.

## Proposed operations

Discover a versioned service using Function 182. Keep the private CCP path separate because the 1.1 local lookup admits NDR only. Names below describe operations, not allocated call numbers. A small SDK should hide transport and perform the final warm return after a successful handoff.

| Operation | Inputs | Result and lifetime |
|---|---|---|
| QUERY | Supported major version | Capabilities, depth, capacity, state and line limits, phase, current invocation kind. No implicit registration. |
| REGISTER | State schema | A fresh transient requests one frame using its actual loader identity. Acquire one stack-wide service hold on the first push. Reject when busy or full without changing the parent. |
| RUN | State bytes and one counted command line | Validate both lengths and copy both before publishing. The caller then exits. A second publication cannot overwrite the first. |
| CLAIM | One-use ticket and expected schema | On a verified return, consume the ticket and copy saved bytes to the new instance. Never return a bank address. |
| EXIT | Current active instance | Pop this level. Resume its parent after ordinary queues drain. Release the hold after the last pop. |
| PAUSE | State bytes | Save and inhibit automatic return. Preserve the hold. Ordinary commands and batch input continue. |
| WAKE | Paused session | Enable one return after existing work. Starting another shell while paused returns busy in this design. |
| CLEAR | Session escape or cold reset | Discard all frames, outstanding actions and tickets. Release the shell hold. Make repeated cleanup harmless. |

Caller identity comes from the current launch, not a self-reported filename. Bind ownership to the live invocation and top frame. Pass the ticket through launch metadata available only to the intended invocation, never through a magic command tail. A caller can use QUERY to distinguish a fresh launch from a return. A fresh launch processes normal arguments. A return receives saved state and no replayed argument tail. Version mismatches fail before state is exposed.

Suggested logical statuses are OK, UNAVAILABLE, VERSION, BUSY, FULL, OWNER, INVALID, STALE, CHANGED and CORRUPT. Return lengths explicitly. For the next experiment use a versioned request with operation, input length, output capacity and status. Validate spans before copying and keep failed requests unpublished. The public leaf currently takes one byte in E. It cannot silently acquire a DE pointer convention. Evaluate a bounded copy adapter against staged byte transfers before assigning registers or numbers. No code-size claim is made for either.

## Dispatch and recovery

1. Check for operator escape at a CCP boundary before choosing input. A dedicated escape must still work when the optional service cannot respond. Use existing cancellation paths to stop active batch and pending work for an explicit emergency escape, report that cancellation and enter a clean editor. No reserved key is selected. This cannot interrupt a hung COM without external intervention.
2. A running shell returning without RUN, EXIT or PAUSE is an abnormal exit. A reloaded shell that never claims its ticket is also abnormal. Clear the stack and show one diagnostic. Do not reload it again. A cold boot invalidates every prior session.
3. Under normal conditions preserve SUBMIT, then multiple-command pending text, then one shell action, then keyboard. A queued request stays private until selected. Reserve it against another registration while the caller's earlier commands drain. Never overwrite those commands.
4. Consume RUN before dispatch. Use the ordinary CCP path for variables, aliases, CPX, COM lookup, batch processing and command errors. Preserve the existing cancellation policy of those sources. A missing ordinary command reports the normal error and still allows return. No universal COM exit status is assumed. A COM that registers while the parent waits becomes its child. The parent waits for that child to exit.
5. With no queued work and a waiting frame, issue one ticket and reload the stored DU and COM directly. Bypass PATH, aliases, CPX, command fallback and history for this internal return. Preserve the session's current DU. Verify medium generation and image identity before transferring control. Missing or changed media, incompatible schema, a failed return load or a bad frame cancels the stack with one diagnostic. Do not start an alternate same-named file. If the loader cannot establish identity, fail closed.
6. Keep current DU, PATH, aliases, variables and history shared. A shell can save its own browsing location. Never roll back unrelated session changes. A future task would need its own stack, command storage and ticket domain.

Hold the service from first registration through final cleanup, including pauses and application execution. Both removal and replacement must refuse while busy. The existing HOLD, RELEASE and IDLE routines in src/banked/rsx-leaf.mac are candidates. Verify that warm returns preserve a protected hold and that another client cannot release it accidentally. A failed hold must refuse registration. If service integrity fails, the CCP must disable automatic reentry independently and leave repair to recovery or cold boot.

## Storage experiment to run next

One example frame is 36 bytes. Allow 2 bytes for drive and user, 8 for a padded COM basename, 2 for a media generation, 2 for an image fingerprint, 1 for a state schema, 1 for length, 16 for shell state, 2 for a frame check and 2 reserved. A 16-byte session header could hold version, depth, phase, flags, ticket serial, active ticket, invocation generation, command length, last result, and two two-byte checks. Never wrap a live identity silently. Reject exhaustion and require a fresh session. Small checks detect accidental changes only. They provide no authentication. Reliable media generation, including remounts, remains an open prerequisite.

| Layout | Protected data | Consequence |
|---|---:|---|
| Two frames and inline request | 16 + 72 + 40 = 128 bytes | At most 40 command bytes with length in header |
| Three frames and inline request | 16 + 108 + 4 = 128 bytes | Four command bytes are inadequate |
| Three frames and separate request | 124 + 128 = 252 bytes | Supports 125 text bytes plus three spare bytes |
| Four frames and separate request | 160 + 128 = 288 bytes | Frame store alone exceeds one leaf workspace |

Prefer the third layout for the next measurement. Three is a trial capacity. The existing 128-byte mutable workspace can carry the header and three frames. No independent 128-byte command allocation has been proven available. The leaf's 768-byte reservation is not a general allocator. Its deferred transfer buffer has existing ownership and lifecycle rules. Do not count it as free. No expansion of common memory, application bank reservation or TPA reduction is authorized. Avoid making MMS a prerequisite.

## Evidence and next gate

Run python3 -B -m unittest -v in this directory. The model tests ordering, recursive names, capacity, state and line bounds, wrong owner, replay, identity mismatches, missing return, unplanned warm return, pause, hold semantics, emergency escape and serial exhaustion. The model represents the loader with tuples, hold with a Boolean and queue presence with flags. It does not perform file I/O, run COMs, authenticate callers, implement checksums or exercise actual RSX management.

Before integration, establish an owned command store and transport, then repeat the four guest profiles with three independently registered levels, same-name recursion, simultaneous queues, stale tokens, media changes, malformed frames, active unload and replacement, escape, cold boot and maximum COM. Measure linked bytes, stack high-water marks and inactive prompt cost. The owner's review is required before production changes.
