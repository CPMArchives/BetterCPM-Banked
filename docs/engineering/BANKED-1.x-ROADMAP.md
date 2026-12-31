# BetterCP/M Banked 1.x release roadmap

Adopted 19 December 2026 after [Banked 1.0](https://github.com/CPMArchives/BetterCPM/releases/tag/banked-v1.0). Reviewed against Banked 1.3 on 27 December 2026.
Banked development continues on `main` in [BetterCPM-Banked](https://github.com/CPMArchives/BetterCPM-Banked). The original BetterCPM repository hosts Standard.

## Delivered through Banked 1.3

The numbered headings below preserve the original plan. This table records
what users can run. Outstanding work from an earlier milestone has no new
release date.

| Release | Delivered | Where to start |
| --- | --- | --- |
| [1.1](BANKED-1.1-ACCEPTANCE.md) | 63 KiB TPA, 62 KiB fallback, virtual media, RAM256, FAT12/16/32 image access and RomWBW Combo installation | `MOUNT`, `DUP`, `CONFIG` and `ASSIGN` on supported platforms |
| [1.2](../releases/BANKED-1.2.md), retained in 1.3 | Memory Management System (MMS), banked objects, reservations, transfers, mappings, recovery and memory accounting | [MMS guide](../user/MMS.md), `STAT MEM DETAIL`, `CONFIG /SHOW` and the SDK |
| [1.3](../releases/BANKED-1.3.md) | Three nested sequential shells with pause, return and recovery | [Shell guide](../user/SHELLS.md), `RSX LOAD SHELL`, `MENU`, `FILES` and `WAKE` |
| 1.3 | Extended command processor (ECP) and user-defined file associations for documents and scripts | [Association guide](../user/ASSOCIATIONS.md) and `CONFIG /ASSOC` |
| 1.3 | TCAP 2.0, ANSI, DEC and VT52 personalities, screen regions, overlapping windows, drop-down menus and screen restoration | [Terminal guide](../user/TCAP-BANKED.md), `MONITOR ANSI`, `TDEMO` and the [SDK region library](../../sdk/banked/tcap/README.md) |

The [1.3 qualification record](evidence/2026-12-27-banked-13/README.md)
covers the combined 63 KiB MMS and TCAP system on cpmsim and emulated
RomWBW. Ordinary 63 KiB and 62 KiB keep BASIC, shells and associations.
The original cpmsim 1.3 ZIP selects the full profile with `sh Start.command mms`.
RomWBW MMS remains restricted to disposable emulator media.


## Design principle — an integrated, composable working environment

Adopted 26 December 2026. BetterCP/M Banked is intended to be an integrated
working environment, not a collection of unrelated features. The standard
of success is both what an individual facility does and what users can
accomplish by combining it with other facilities. Z-System is the
inspiration for this principle; Banked's own architecture and public
interfaces determine its implementation.

- Prefer shared, documented system services and consistent conventions to
  incompatible, application-private implementations of the same function.
  Use the command environment, named directories, memory management,
  command execution, shell and terminal services where appropriate.
- Make facilities usable independently as well as in combination. Allow
  users and third-party applications to compose their own workflows
  without modifying the CCP or requiring a particular menu, editor or
  file manager.
- Specify the ownership and lifetime of shared state, context restoration,
  command results, cancellation, failure behavior and resource cleanup
  across component boundaries. An absent or failed optional component
  must not make the base environment unusable.
- In each significant design or feasibility study, identify the relevant
  existing services, describe how independent components can participate,
  and assess at least one realistic combined workflow where applicable.
  Document working combinations and qualify the relevant interactions,
  not just each component in isolation.
- Preserve CP/M 2.2 compatibility, the full advertised 62 and 63 KiB TPA
  profiles, existing protection decisions and bounded resource use.
  Integration does not justify compulsory dependencies, a particular
  private ABI, uncontrolled resource consumption or a change to existing
  milestone and completion decisions.

The aim is to make the system useful, discoverable, customizable and
enjoyable to explore. Users should be able to discover productive
combinations that the original designers did not anticipate.

## Completion criteria

The original milestones describe engineering priorities. Assess the
architecture and the distribution separately.

### Architectural completion

The 1.x architecture is complete when the six projects below and their
essential supporting services pass their demonstrations and the
[release checks](#requirements-for-every-release) on supported profiles.
Document the interfaces so another program or command processor can use
them. The order expresses engineering priority. It assigns no new release
numbers.

| Priority | Project | Status through 1.3 | Remaining demonstration |
| --- | --- | --- | --- |
| 1 | Memory management system (MMS) | Delivered | Retest allocation, transfer, cleanup and batch input as regressions. |
| 2 | Dynamic CPX 2.0 | Open. The 1.3 CCP is fixed. | Load RCP.CPX at startup and add and remove a second package without shrinking the TPA. |
| 3 | Shared system-information services | Partial. MMS and STAT report memory use. | Compare independent queries with STAT across resource types and distinguish zero from unavailable values. |
| 4 | Command environment | Partial. Named directories, PATH, editing and recall are available. | Replace the CCP without losing definitions and restore selected definitions safely. |
| 5 | Scripting and automation | Partial. ECP launches configured scripts. | Branch on queries and command results, handle errors and restore the environment. |
| 6 | Automatic volume management | Open. Explicit mounting is available. | Select a volume by directory name while protecting fixed drives and active mappings. |

Essential supporting services include bank-safe TCAP and CCP-independent
session state, raw recovery when startup fails, and enough STAT and CONFIG
support to inspect and configure the resources these projects use.
Qualify those capabilities with the projects that depend on them. Broader
terminal coverage, recovery enhancements, hardware-aware FDF filtering,
additional FAT operations and new media formats can proceed separately.

### Distribution completion

The 1.x distribution is complete when the architecture is complete and
the planned applications, utilities, documentation and installation media
work together in the shipped kits. Verify the 1.5–1.8 demonstrations from
the installed media, including BetterDE/BUG, TED, HELP, file management,
archives, backup and diagnostics. Check manuals, examples and HELP against
the shipped commands on each supported profile.

Applications and utilities may ship independently as they become ready.
The architecture can be declared complete while work on 1.5–1.8 continues.
New [optional extensions](BANKED-EXTENSION-IDEAS.md), additional platform
ports and feasibility studies do not hold up either decision. See the
[Z-System productivity programme](#z-system-productivity-programme--approved-roadmap-scope)
for additional approved roadmap scope without new release assignments.

## 1.1 — Virtual storage, RomWBW integration and 63 KiB TPA

The [1.1 acceptance results](BANKED-1.1-ACCEPTANCE.md) cover 63 and 62 KiB
startup, maximum program size, oversized program rejection, image creation
and mounting, RAM disks, 512 MiB access and saved assignments. Both HD1K
and HD512 Combo installation and upgrade paths passed on emulated media.
The [TPA and Combo tests](BANKED-TPA63.md) cover fragmented FAT images.
Keep those workflows in release regression testing.

DUP /CREATE still needs contiguous free space. General host file operations,
hot swapping, GPT and extended partitions remain separate. Physical RC2014
hardware is outside the emulator evidence. Keep the [original qualification plan](https://github.com/CPMArchives/BetterCPM-Banked/blob/1d74b5cdf8cb7d57a8b149ed078f91e53b87b84b/docs/engineering/BANKED-1.x-ROADMAP.md#11--virtual-storage-romwbw-integration-and-63-kib-tpa) for detailed regression requirements, including interrupted writes and preservation of unrelated files.

## FAT work after 1.1

- Explore listing and copying individual host files, moving, renaming
  and deleting files, and creating and managing directories. Protect
  mounted images across all drive letters before allowing metadata changes.
- Consider host FAT formatting only if user demand warrants it.

These items have no committed release date. RomWBW users can use
FAT.COM for individual file operations in the meantime.

## Optional RSX utilities

Develop and publish [standalone RSX utilities](BANKED-EXTENSION-IDEAS.md)
individually as they become ready, independently of numbered OS releases.
Candidates include scrollback, keyboard macros, keyboard remapping and
file timestamping. None gates 1.1. RAM disks are already implemented in
Banked's storage subsystem. See [user-sized RAM disks](#user-sized-ram-disks) for the planned extension.

## Platform priorities

**RomWBW through HBIOS is the principal contemporary hardware target.**
Preserve the firmware proxy and the user's existing ROM. Report each
tested firmware and board configuration separately. The earlier HD512
engineering build mapped up to sixteen native slices. The single-slice
installer has a narrower native mapping, described below.

**RomWBW installation policy.** Distribute hd1k_banked.img and
hd512_banked.img as the primary installation files. Support the usual
RomWBW Combo assembly and individual slice installation workflows without
requiring a Banked installer. Offer Install-Banked.html as an optional
offline way to select a free slice and create a new image. Build both
paths from the same slice bytes and verify identical output on each
official Combo layout. See the [installation guide](../user/INSTALL-SLICES.md).

**Native slice access.** CONFIG and ASSIGN.COM share the same live
drive map and CONFIG /SAVE records. Retain A: on the real boot slice
and discover bootable neighbours on the Combo image. Keep REBOOT.COM
available to return to firmware. Verify actual HBIOS unit and slice,
both HD1K and HD512, cold restore, duplicate and bounds checks and
unrelated slice preservation. See the [command examples and supported
subset](../user/INSTALL-SLICES.md#working-with-the-other-systems).

**Virtual media shipped in 1.1.** MOUNT supports read-only browsing of
existing FAT12, FAT16 and FAT32 folders with `MOUNT /DIR USB0:/SIGM/`. It lists names and
sizes without changing drive assignments. DUP creates a formatted blank
image in an existing folder using the selected FDF definition and refuses
to overwrite an existing file.

Retest the workflow from the CP/M prompt. Create an image, find it in
the listing, mount it, copy a file, eject, remount and verify the file.
Check that existing images remain intact and the selected TPA is preserved.
Keep general host file management separate from the 1.1 image workflow.
DUP formats CP/M filesystems inside images. Formatting the host FAT
volume is a separate operation.

Keep cpmsim as the regression reference and IMSAI Z80 as the priority
vintage target. Keep RC2014-specific paging in the platform adapter,
separate from the portable HBIOS interface.

See the [62 KiB HBIOS experiment](BANKED-HBIOS-62K.md) for the emulator results and remaining hardware tests.

## Requirements for every release

- Preserve CP/M 2.2 application compatibility and verify the advertised TPA on
  each supported profile, including the 62 KiB (63,488-byte) three-bank
  reference system at both 8000h and C000h splits.
- Document additional RAM requirements for optional features and handle
  insufficient memory without damaging the running session.
- Maintain parity with Standard where practical. Record intentional differences.
- Publish application interfaces with the facilities that use them.
  Update manuals and HELP, and run compatibility and memory regressions.
- Check each utility's “For detailed help” instruction on the shipped disks.
  Verify the named topic opens from the startup prompt and a work area.

## Earlier release milestones

The 1.0.x sections preserve historical scope and disk layouts. Use the
[1.3 installation guide](../releases/BANKED-1.3.md) for current media.
The [1.0 architecture roadmap](2.0-ARCHITECTURE-ROADMAP.md) records the
earlier design stages and review policy.

## 1.0.1 — Complete the distribution

Audit the full Standard utility suite, adapt programs for Banked, and supply
manuals, HELP and installation instructions. Document the limits of informational
CPX, read-only MOUNT and offline SYSGEN. Keep incompatible Standard disk tools
off the guest command path. Reserve functional expansion for later releases.

**Demonstration.** Install from the extracted distribution, exercise the utilities,
restart and independently check compatibility, terminal behavior and TPA.
Exercise the recovery console with startup skipped, ANSI suppressed and a
damaged installation record. Verify the offline restore path.

## 1.0.3 — Distribution reorganization

Consolidate utilities and overlays in B0 on an 800 KiB disk. Put documentation
in C0, examples in D0 and only the startup script in B31. Reserve E through P
for work. Run qualification programs on disposable copies. Preserve the boot
store on physical A and the existing guest A mapping.


**HELP access.** Reproduce the 1.0.2 browser report where `STAT /HELP`
directs the user to `HELP STAT` and the prompt at `B1 [LAB]>` returns `?`.
Compare the startup PATH with the named-directory example. Try both
`HELP STAT` and `F0:HELP STAT` to distinguish finding HELP.COM from finding
HELP.LBR and its STAT topic. Verify the documented workflows from B31,
B1 (LAB) and H0 in cpmsim and Try It Live! Preserve the user's drive,
user area and search path. Document how to reach help with a custom PATH.

**STAT paging shipped.** `STAT MEM /PAUSE` pauses on the release disk.
Space continues and Q exits. Keep wrapped lines, batch output and HELP
coverage in the regression checks.

## System services without a release number

**Delivered memory services.** The [MMS implementation](../../src/banked/mms/README.md)
supports allocation, reservations, transfers, mappings and cleanup.
[Deployment tests](MMS-DEPLOYMENT.md) cover startup recovery, SDK clients,
CONFIG and STAT. Keep the broader system-information interface open.

**Recovery console design review.** Use the existing raw console to answer
“What failed, which settings will this boot use, and what can I safely try?”
Start with a bad saved drive assignment and an unusable terminal. Show the
failed step and distinguish installed defaults from saved choices before
boot. Keep diagnostics available without the CCP, a filesystem or TCAP.
Measure the boot space cost on both splits. Persistent repairs and a general
command interpreter would require separate design decisions.

- Preserve application access to extended memory without task switching.
  Keep the per-build [memory budget](BANKED-TPA63.md#memory-budget) for
  both TPA layouts. Retest allocation, ownership, transfer and reclamation.
  Evaluate future snapshot workloads separately.
- Let applications, utilities and command processors query the same read-only
  system information. Return numeric values directly. Define units, resource
  selection and how to distinguish unavailable information from zero.
- Expand STAT to report current memory, banks, RSXs, disks, cache, devices,
  terminal and environment. Use CONFIG for settings and saved configurations.
  Keep comparisons over time in the monitoring tool.
- Coordinate hardware-aware FDF filtering with Standard. Allow several physical
  profiles per logical format. Distinguish drive and controller limits, read
  and write capabilities, virtual images and incomplete evidence. Keep plausible
  formats visible and validate selections when applied.
- Retest TCAP across bank changes. Establish CCP-independent session
  storage and budget memory for remaining command and storage work.

**Remaining integration demonstration.** A third-party program uses extra memory without managing bank
switching, reports the same free space as STAT for an unchanged drive and
releases its resources on exit.

### User-sized RAM disks

**Approved scope, 27 December 2026. No release assigned.** Let the user
choose any RAM disk size up to all memory available for disk storage.
Keep RAM256 working for existing configurations. A user should be able
to request 384 KiB, for example, without waiting for a new named format.

- Show the maximum currently available before allocation. Account for system
  memory, existing reservations, active allocations and management overhead.
  Preserve the 63 KiB TPA. Allow a request for the entire remaining capacity.
- Accept sizes independent of physical bank boundaries. Determine the smallest
  viable disk and sizing increment during design. Show the effective size
  and usable file space after directory and allocation overhead. Explain
  any rounding before applying it.
- Coordinate with MMS so disk storage and applications cannot claim the same
  RAM. Return released capacity to the pool. If a request cannot fit, report
  the available maximum and leave existing disks and files intact.
- Test a nonstandard size, the maximum, one increment beyond it, allocation
  with an active application, and recovery of free memory after disk removal.
  Do not erase a populated disk implicitly. Keep RomWBW firmware ownership
  and MD0 activation rules unchanged.

## Feasibility studies

These investigations carry no delivery commitment. The MMS service itself
has shipped. The studies below concern new uses and alternative backends.

### MMS demonstration candidate — BDS C

**Feasibility study only (24 December 2026).** After an independently
working extended-memory manager is available, investigate whether BDS C
can compile larger or more complex individual C source modules by
placing its compiler symbol table or other suitable working data in
extended memory. Preserve ordinary CP/M compilation and the maximum
executable size supported by the target TPA; do not claim that larger
compiler workspace permits a larger transient executable.

Use the original [public-domain BDS C distribution and compiler/linker
source](https://www.bdsoft.com/resources/bdsc.html) as the reference.
Establish the unmodified compiler's memory and symbol-table limits,
trace accesses and both compiler passes, and assess the smallest useful
adaptation through the MMS allocation and transfer interface. Measure
memory overhead, compilation time and output compatibility on ordinary
workloads, plus a source module that exceeds the original compiler's
workspace. Include resource exhaustion, cleanup and operation without
spare banks; preserve a viable ordinary-memory path.

A successful demonstration would show a source module that the original
compiler cannot compile because of workspace exhaustion being compiled
by the adapted compiler using MMS, with independently verified output.
This is a candidate investigation, not a commitment to modify or
distribute BDS C, nor a prerequisite for releasing MMS.

### Post-1.1 engineering reassessment — reclaiming RomWBW RAM disk banks

The released experimental RomWBW MMS profile already supports explicit
MD0 reclamation on disposable emulated media. Activation destroys RAM disk
contents. See the [activation and recovery limits](../user/MMS.md).

The open question is whether firmware can provide a reversible,
data-preserving alternative without rebuilding or reflashing RomWBW.

Use disposable emulator images to test whether HBIOS can exclude the
reclaimed banks from all MD0 accesses, including direct firmware calls.
Check that existing RAM disk files survive, that unsupported firmware
and failed setup leave the original allocation intact, and that a
firmware restart restores the original layout before another OS boots.
Compare the result with storing task snapshots in a reserved RAM disk
file using the standard HBIOS interface.

### Virtual consoles as a system service

**Deferred investigation only (24 December 2026).** Evaluate virtual
consoles together with single-user task switching, after extended
memory management and other foundational work are in place. Do not
commit to a standalone virtual console subsystem or a release milestone.

The study should consider a CCP-independent service that can maintain
several logical screens on one terminal.

The service owns each screen, cursor, attributes and terminal interpreter
state. Use TCAP to render that state on the attached terminal. Reserve
screen buffers through the shared memory manager and account
for them in STAT MEM. Keep the 62 KiB TPA intact. If memory or terminal
capabilities are insufficient, preserve the ordinary console and keep
raw recovery available independently.

**Demonstration.** With one program running, display a diagnostic console,
then restore the original screen, cursor and input focus. Repeat with
limited terminal capabilities and with no spare banks. Verify that a
failed request leaves the active console usable and leaks no memory.

### Single-user task switching — feasibility study

**Deferred investigation only (24 December 2026).** Resume the
[task switching study](BetterCPM-Banked-Task-Switching-Handoff.txt)
with virtual consoles after extended memory management and other
foundational work are in place. Commit only to feasibility studies,
not production implementation or a release milestone. Reassess the
user benefit against the measured engineering, memory, performance
and compatibility costs before any implementation commitment.
Only one task runs at a time; general multitasking is out of scope.
Preserve each profile's full TPA in the study.

**Prerequisite for parking a task.** The platform must identify spare
banks or pages explicitly. Exclude firmware, RAM disk, loader, resident
services, active application and common memory. Reserve the whole task
and screen allocation before changing focus. Test owner and generation
checks, bounded transfers, release and rollback with zero, insufficient
and sufficient space. Verify a failed reservation leaves the running
program, disk mappings and other owners unchanged. Never shrink MD0
automatically. Keep the scheduler out of the storage loader.

**Evidence from the 19 December 2026 study, _Parking a 62K program_
(baseline `fd911aed`).** Two cooperating Z80 probes completed 100 verified
returns at each cpmsim split (8000h and C000h). The experiment replaced
the gateway and ran without BDOS or firmware. Both stock RomWBW profiles
ran one transient and had no spare application banks. A host model tested
two logical screens, allocation contention and rollback. Resuming two
unmodified applications under Banked remains unproven.

**Memory budget.** The [host model](BANKED-TPA63.md#memory-budget)
packs page zero, one TPA, a 22-byte register frame and two 4 KiB screens
into one allocation. Minimum totals are 71,958 bytes at 62 KiB and
72,982 bytes at 63 KiB, before additional OS state, allocator overhead
or scrollback. Both require three 32 KiB banks or five 16 KiB pages. The measured switch code, frame, transfer
window and temporary pushes total 297 bytes. The study baseline had 148
bytes free in common RAM. The [HBIOS bank discovery build](BANKED-HBIOS-62K.md#varying-the-hbios-application-pool)
has 171 bytes free and a tested seven-bank profile for the next experiment. Test reuse of the idle transfer window and move saved
state into private RAM. Measure peak stack use with the real gateway.

**Next experiments, in order**

1. Retry one outer BDOS Function 1 console read with a single task.
   Verify queued input arrives exactly once, the switch request never
   echoes and the firmware interrupt vector is restored. Defer switching
   while firmware, nested calls or disk transfers are active.
2. Qualify two virtual consoles on one endpoint. Use TCAP for repaint
   and the shared extended-memory allocator for separate screen, task,
   application and debugger storage. Test resource exhaustion and failed
   repaint before transferring input focus.
3. On an expanded profile, run BIG and OVER in each task and resume an
   unsaved full-screen edit after using a second unmodified application.
   Protect the parked task's volume until file conflicts can be detected.
   Test conflicting writes, renames and deletes, Ctrl-C, exit, failed
   restore and device loss. Verify safe refusal on the stock profile
   in Banked itself. The study's refusal check ran in ROOM.COM.

Include [volume ownership](BetterCPM-Banked-Mount-Handoff.txt) in the
task switching study. A parked task retains its mappings and protection
against conflicting access through any alias. Establish the ownership
rules before allowing a second task to reuse a drive.

## 1.2 — Command environment

The 1.2 heading records the original milestone. MMS shipped in 1.2.
The remaining command-environment work below carries forward.

### Dynamic CPX 2.0

Banked 1.3 reports a fixed CCP in `CPX LIST`. Implement startup loading, runtime
loading and unloading, and an inventory of installed packages. Document
how a CCP dispatches commands and how packages initialize, release
resources and survive a transient program's return to the prompt.

**Demonstration.** Boot with RCP.CPX on disposable media. With the
corresponding COM files off the search path, exercise DIR, TYPE, REN
and ERA. Load a second package from the prompt, invoke its command and
run a maximum-size COM program with both packages installed. Verify
both packages still work, then unload the second and confirm that its
command disappears while RCP.CPX and PROMPT still work. Check that a
failed load leaves the inventory, free memory and commands unchanged.
Repeat at 62 and 63 KiB on supported profiles.

### Session environment and replacement CCPs

Named directories, PATH, command-line editing and history recall already
work. Complete the shared environment contract for replacement CCPs.
Verify integration of variables, aliases, ordered collections, protection,
computed system values, PATH, PROMPT and history. Support deferred expansion,
alias arguments, selective saving and restoration, nested EPUSH/EPOP and an
independent PUSH/POP location stack. Document access for replacement CCPs.

Preserve BVAR v1/v2 imports and the distinct replacement and merge behavior
of VAR /LOAD and VAR /MERGE. Respect protected values during restoration.
History and `%COMMAND%` retain exactly what the user typed. Resolve the previous
line before recording the new submission.

**Demonstration.** Restore yesterday's aliases while retaining today's variables.
Change CCPs without losing definitions. A failed import leaves the session intact.

## 1.3 — Automation and scripting

**Shipped in 1.3.** [Nested shells](../user/SHELLS.md) use one RSX for
up to three sequential levels. MENU and FILES rebuild their screens on
return. A temporary prompt and WAKE let the user leave and resume a menu.
[ECP and file associations](../user/ASSOCIATIONS.md) select handlers for
documents and scripts while retaining normal COM precedence.

**Remaining automation work.** Provide nested IF–THEN–ELSE, compound
conditions, comparisons, command results, parameterized system queries,
error handling and explicit environment preservation and restoration.

**Optional support for program return codes.** Consider CP/M Plus BDOS
Function 108 if enough bundled utilities can report meaningful results
to scripts. Distinguish failures
the CCP detects, such as a missing command or a load error, from results
reported by a program. If a legacy program supplies no status, treat its
outcome as unknown. Never infer success or reuse the previous command’s
result.

**Demonstration.** A script checks B: for 100 KiB free, distinguishes insufficient
space from an unavailable drive, handles the copy result and restores temporary
definitions.

## 1.4 — Further mass storage work

Build on the 1.1 virtual disk system. Extend integration across platforms
and qualify larger mixed-volume workloads, including the HUMONGOUS RCP/M
archive collections. Preserve the existing single 512 MiB filesystem
support and test allocation, directory and addressing limits together.

**Demonstration.** Exercise small A: and large P: together through the last
record, disk-full handling and cold restart. Verify directory and free-space reports.

### MOUNT and optional automatic mounting

Extend explicit MOUNT operations with automatic selection and volume
locking through a shared system service. Support explicit mounting
independently of NDR. Let NDR resolve a directory marker to a volume
and user area and request a floating drive through that same service.
Keep fixed assignments stable. Preserve existing drive and user names
when automatic mounting is disabled.

**Disk-image library.** Generalize the 1.1 RomWBW image library workflow
across platforms. Keep automatic mounting optional and independent of
the number of image files in a collection.

**Demonstration.** With I: through L: floating, enter `INFOCOM:` to
select the marked user area. Reuse an existing mapping when possible.
Fill the pool and request a fifth volume. Reclaim only an eligible
drive or refuse without changing the session. Testing a parked editor
and its volume ownership belongs to the deferred task switching study,
not this release's acceptance criteria.

See the [MOUNT feasibility handoff](BetterCPM-Banked-Mount-Handoff.txt)
for discovery, failure tests and the relationship to task switching.

## 1.5 — BetterDE/BUG

Keep debugger state outside the application's TPA. Support breakpoints, stepping,
register and cross-bank inspection, symbols, disassembly, memory snapshots,
comparisons and reversible patches.

**Demonstration.** Stop a full-TPA program twice and identify the bytes that
changed between stops while preserving the application's workspace.

## 1.6 — Architectural maturity

The owner approved a system-wide architectural review beginning with the CCP.
Banked 1.6 has no major new user-facing features planned.

Start by identifying which subsystem owns each piece of state, who can
change it and how callers recover when an operation fails. Follow those
dependencies through BDOS, BIOS, bank switching, RSX and CPX loading, MMS,
device drivers, storage and the build system. Include recently completed
subsystems. Retain a sound design when a change offers no clear benefit.

Judge proposals on simplicity, elegance, modularity, efficiency, portability
and reliability. For example, changing the location of a variable buffer
should leave command dispatch unchanged. Check the design against actual
linked memory use, interrupt responsiveness and recovery on cpmsim and
RomWBW. Preserve the 63 KiB default TPA, 62 KiB fallback, 512-byte resident
MMS ceiling, seven cumulative RSX admissions, existing bank requirements,
firmware compatibility, storage ownership and application behavior.

<a id="16--ted-help-and-terminal-services"></a>

## Deferred — TED, HELP and terminal services

The following expansion plans previously occupied the 1.6 slot.
Their next release is unassigned. Existing capabilities remain supported.

Expand TED with larger documents, multiple buffers, undo and redo, split views
and a persistent clipboard.

HELP already supports direct topic lookup and STAT paging guidance.
The `HELP ASSOC` heading fix passed on fresh 62K, 63K and MMS disks for
the cpmsim refresh. The original 1.3 ZIP still needs the
[association guide](../user/ASSOCIATIONS.md).
Expand subject browsing and cross-references across the Banked reference.
Cover resident commands, utilities, named
directories, startup and recovery. Give each command its syntax, options,
worked examples using the shipped disks, common errors and related topics.
Explain differences from Standard where they affect the user's task.
Keep quick help concise and use the full topic for examples and explanations.
Check that every index entry and cross-reference resolves on the release media.

**Demonstration.** From LAB, browse from the memory topic to STAT, find
`STAT MEM /PAUSE` and follow a related link to RSX. Confirm that direct
`HELP STAT` reaches the same topic.

TCAP 2.0 shipped in 1.3. Extend terminal coverage and limited-terminal
support. Help that suspends another application remains conditional on the
[virtual console study](#virtual-consoles-as-a-system-service).

**Demonstration.** Switch TED buffers, preserving text and cursor position,
and consult HELP independently at the command prompt.

<a id="popup-windows-and-screen-region-management--feasibility-study"></a>

### Popup windows and screen-region management — delivered in 1.3

The [SDK region library](../../sdk/banked/tcap/README.md) provides a bounded
viewport, relative drawing, clipping, scrolling, focus and two overlapping
popups. TDEMO shows drop-down menus, dialogs and restoration of covered
cells, attributes and cursor position. [Screen replay](evidence/2026-12-26-tcap-regions/README.md)
documents the tested behavior. The client owns its display while drawing.
Unrelated console output can bypass these controls.

Further work could generalize the single-client library to multiple
cooperating clients or alternative display backends. Preserve the 63 KiB
TPA and BASIC fallback. No extra mandatory bank is approved.

System-wide hotkey popups over unmodified running applications and
independent virtual screens remain conditional on the separately deferred
[task switching and virtual console study](#virtual-consoles-as-a-system-service)
and appropriate console ownership. The cooperative single-display service
does not rescind that deferral or commit to full terminal virtualization.

## 1.7 — File management, archives and backup

Use extended memory for verified COPY and MOVE transfers, single-drive DUP,
larger sorted DIR listings, SEARCH across disks and archives, MOUNT format
identification and registration, and reduced NOAH overlay and temporary-file
use. Cover selective and incremental backup, file and volume restoration,
and deleted-file recovery where allocation permits.

**Demonstration.** Duplicate and verify a disk with one drive and sufficient
memory. Restore selected files and a complete volume from backup.

## 1.8 — System administration and diagnostics

Provide resource monitoring, snapshots and comparisons over time. Include
memory ownership, RSX dependencies and service inventories. Use DIAG to
check correct operation and TRACE to record ordered BDOS, BIOS and RSX
activity. Keep MONITOR.COM for terminal selection. The 63K MMS profile
supports BASIC, ANSI, DEC and VT52.

**Demonstration.** Show what changed when an RSX loaded, check its state
and trace the relevant calls. STAT continues to report current conditions.

## Z-System productivity programme — approved roadmap scope

Adopted 25 December 2026 following a comparison of the released
[Banked 1.1](../releases/BANKED-1.1.md) with the mature Z-System environment
(ZCPR 3.3/3.4, NZ-COM and Z3PLUS). The objective is a productive, enjoyable,
customizable CP/M working environment, not a clone of Z-System or a promise
of its private binary interfaces. Preserve CP/M 2.2 compatibility and the
full advertised 62 or 63 KiB TPA with optional facilities active. Evaluate
user benefit, usability and measured costs on each supported platform.

This programme adds the identified productivity capabilities to the roadmap.
It does not renumber releases, change the six-project architectural
gate for architectural or distribution completion. The comparison records
original targets alongside delivered capabilities. Unfinished work has
no revised release assignment. Applications and optional extensions may
be delivered independently.

### Coverage of the original Z-System comparison

All 19 entries in Part Two of the released Banked 1.1 comparison
("Where Z-System is still ahead") are in scope. The crosswalk below makes
each explicit; the detailed requirements follow for unassigned work.
Status below reflects the released 1.3 profiles.

| Z-System capability | Banked delivery |
| --- | --- |
| Dynamically loadable resident command packages (RCP) | Open. CPX LIST reports the fixed CCP. |
| Flow command packages (FCP) | Flow control remains open. Investigate independent command packages. |
| Advanced parameterized aliases (ARUNZ) | Complete parameter handling and qualify it with the command environment. |
| Recursive and compound aliases | Bounded nesting, cycle detection and compound flows remain to be qualified. |
| Advanced scripting (ZEX) | Script dispatch shipped. A ZEX interpreter is separate. Branching, queries and recovery remain open. |
| Extended command processor (ECP) | Delivered in 1.3 for file and script resolution. A public interface for alternate resolvers remains open. |
| Automatic execution from command libraries (LX) | Executable command libraries; unassigned |
| Installable command-error handlers | Unassigned |
| Nestable interactive shells | Delivered in 1.3 with three sequential levels, pause and resume. |
| Programmable file-management shells | Study alongside 1.7 file management; unassigned |
| User-defined interactive menus | Unassigned |
| Disk-persistent, searchable command history | In-session recall is available. Disk persistence and broader search remain open. |
| Dynamically loaded I/O packages (IOP) | Loadable console and device I/O services; investigate dynamic activation and removal; unassigned |
| Keyboard macros | Independent optional extensions, subject to I/O hooks and qualification; unassigned |
| Console output redirection and recording | Loadable console and device I/O services; unassigned |
| Password-protected named directories | Directory protection; retain canonical drive/user security and one administrator authentication mechanism (not separate directory passwords); unassigned |
| Wheel-byte privilege convention | Support the application-visible wheel byte and privilege query as part of the existing protection/authentication architecture, with enforcement below the CCP; unassigned |
| Shared application environment | Shared definitions, protection, stacks and replacement-CCP access remain to be qualified together. |
| Extensive ecosystem of integrated applications | 1.5–1.8 and independent application releases; richer full-screen tools, bank-safe TCAP and cross-linked HELP |

### Additional productivity capabilities — release unassigned

- **Extending the 1.3 ECP.** The shipped resolver handles explicit
  extensions, bare script names along PATH and unambiguous documents in
  the current directory. CONFIG stores associations and the resolver
  bounds nested dispatch. SUBMIT-compatible scripts can receive arguments.
  A ZEX mapping still needs a separate interpreter. The current exchange
  is internal. Evaluate a documented interface for alternate handlers and
  independent CCPs, configurable argument templates and reuse by menus
  and file managers. Retain ordinary command precedence, caller context,
  cancellation, ambiguity handling and full-TPA sequential execution.
- **Executable command libraries.** Investigate transparent execution of
  existing COM programs stored in command libraries, as with Z-System LX.
  Preserve explicit drive/user and named-directory addressing, command
  precedence, maximum COM size and caller context. Compare disk space,
  directory entries, launch latency and corruption handling with ordinary
  COM-file distribution. Choose format and loader only after the study.
- **Installable command-error handlers.** Permit a configurable handler to
  report a failed command and offer editing, correction or recovery,
  without confusing command-processor failures with an application's
  unknown result. A failing or missing handler must return safely to
  ordinary error reporting; avoid infinite error recursion and preserve
  pending script state according to the scripting contract.
- **Independent shell clients.** Build on the three-level shell service
  and SDK shipped in 1.3. Qualify additional clients against return,
  cancellation, saved state and recovery. Keep simultaneous tasks separate.
- **Programmable full-screen file-management shell.** Provide a navigable
  directory display, file tagging, group operations, copy, rename, delete,
  viewing and configurable actions that can invoke external programs and
  return to the previous working context. Integrate named directories,
  mounted volumes and TCAP, and protect against accidental destructive
  operations. Study alongside 1.7 file management; actual release remains
  unassigned.
- **User-defined menus.** Provide a text-configurable, full-screen or
  limited-terminal menu interface with nested menus, parameters and
  optional file selection. Use the shell and command interfaces rather
  than hard-coding application-specific command logic into the CCP.
- **Persistent, searchable command history.** Extend the existing history
  facilities with optional on-disk persistence and search across sessions.
  Preserve the raw command and prefix recall decisions; make retention,
  scope, cleanup, storage limits and recording of sensitive input explicit.
  Failure of the history store must not prevent normal command entry.
- **Console and device I/O services.** Investigate loadable, bank-safe
  services for keyboard macros and remapping, console output recording,
  redirection to a file or supported peripheral, and relevant I/O
  interception. Define which BIOS/BDOS paths are captured, ownership,
  re-entry, cancellation, draining and cleanup. Distinguish redirection
  from pipelines, which remain a separate syntax and execution question.
  Do not claim general device hooks from the current leaf RSX interface.
- **Directory protection and privilege convention.** Retain the accepted
  canonical drive/user security policy independent of NDR (EDR-0367),
  whole-drive and user-range protection (EDR-0368), one administrator
  authentication mechanism rather than unique DU passwords (EDR-0369),
  and below-CCP enforcement (EDR-0370). On 26 December 2026 the owner
  approved absorbing the useful wheel functionality into that architecture
  while explicitly retaining support for the wheel byte itself. Provide an
  application-visible wheel byte with the conventional zero (ordinary) and
  nonzero (privileged) meaning, reflecting authenticated privilege state,
  alongside a documented native privilege query for cooperating programs.
  Do not create a separate administrator credential or treat changing a
  compatibility byte as authorization. Study how the byte is exposed,
  synchronized and updated, and how legacy wheel-aware programs and the
  WHEEL utility can participate; exact layout, discovery, write semantics
  and Z-System binary compatibility remain to be determined. The byte is
  a convention for cooperative applications, not the enforcement boundary.
  Individual directory passwords would require explicit reconsideration
  of EDR-0369.

### Security and protection — broader design study (release unassigned)

The wheel-byte discussion identifies a need to examine the overall Banked
security model, not just command-level privilege conventions. Extend the
existing protection architecture rather than introduce a second privilege
mechanism. Scope the study before any implementation decision:

- Define supported use cases and realistic assurances: single-user
  protection against accidental changes, shared/local consoles, dedicated
  applications and RCP/M caller versus administrator operation.
- Review the existing canonical drive/user policy, administrator
  authentication, application-visible status and management interfaces
  as a single coherent design. Distinguish a convenience restriction
  from enforcement and document the limitations of CP/M-compatible
  applications and the available hardware.
- Consider privilege lifetime and restoration across scripts, nested
  shells, ECP and associations, warm/cold restart and remote-session
  boundaries, including safe administrative recovery. Review interactions
  with named directories, volume management, CONFIG, optional extensions
  and shared services; avoid accidental privilege changes.
- Evaluate practical protection of system/configuration files, user data
  and administrator settings, ordinary operation and safe denial, and
  relevant diagnostic feedback. Determine what is worth protecting and
  what cannot reasonably be guaranteed, rather than promising general
  process isolation or adversarial security.
- Compare approaches, compatibility, performance, memory costs and
  operational usability. Account for the accepted principle of
  proportional risk and overhead (EDR-0846). Preserve full advertised TPA
  and existing completion/milestone decisions; quantify any proposed
  core change before seeking approval. Define qualification on supported
  profiles, including ordinary and administrator workflows and recovery.

This is an approved topic for design exploration, not a new release gate,
an authorization to change the core, or a commitment to particular
authentication, access-control or isolation mechanisms. No new security
claims are implied by naming the study.

### Qualification by productive workflows

Apply the [integrated, composable working environment principle](#design-principle--an-integrated-composable-working-environment).
Demonstrate more than isolated command execution. A user should be able to
enter a named work area, invoke a parameterized command, recall and correct
a previous command, run a conditional build script, and move among a menu,
file manager and external utilities before returning to the originating
shell. Demonstrate command-library resolution and error recovery when the
requested command is not found. Reuse the shipped SUB and document
associations in an independent client. Test real ZEX execution with a
compatible interpreter. Capture a build log through an optional
I/O service. Verify clean returns, nesting limits, cancellation, protection,
failed allocation, missing or corrupt files, raw recovery, unchanged
session where appropriate, and the maximum-size COM program with optional
facilities active. Document commands and public interfaces so independent
applications can participate. Compare workflows and measured overhead
with Banked 1.1 and the relevant Z-System facilities.

Historical reference: [ZCPR 3.3 User's Guide](https://gaby.de/ftp/pub/cpm/znode51/specials/manuals/zcpr3.pdf),
[Z3PLUS User's Manual](https://manualzilla.com/doc/6919195/z3plus-user-s-manual)
and [Z-System User's Guide](https://oldcomputers-ddns.org/public/pub/manuals/zcpr/zsystem_users_guide.pdf).
