# BetterCP/M Banked 1.x release roadmap

Adopted 19 December 2026. These milestone assignments govern Banked development
after [Banked 1.0](https://github.com/CPMArchives/BetterCPM/releases/tag/banked-v1.0).
Banked development continues on `main` in [BetterCPM-Banked](https://github.com/CPMArchives/BetterCPM-Banked). The original BetterCPM repository hosts Standard.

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

Revised 24 December 2026. [Banked 1.1](BANKED-1.1-ACCEPTANCE.md) delivered
virtual storage, RomWBW integration and the 63 KiB TPA. It brought much of
the original 1.4 storage work forward. The remaining milestones retain
their numbers. Assess the architecture and the distribution separately.

### Architectural completion

The 1.x architecture is complete when the six projects below and their
essential supporting services pass their demonstrations and the
[release checks](#requirements-for-every-release) on supported profiles.
Document the interfaces so another program or command processor can use
them. The order expresses engineering priority. It assigns no new release
numbers.

| Priority | Project | Evidence of completion | Milestone |
| --- | --- | --- | --- |
| 1 | Memory management system (MMS) | An application reserves, transfers and releases data across banks. The system reclaims abandoned allocations and preserves batch input. | Unassigned |
| 2 | Dynamic CPX 2.0 | Load RCP.CPX at startup, add and remove another command package at the prompt and retain the full TPA. | 1.2 |
| 3 | Shared system-information services | An independent program and STAT agree on resource values and distinguish zero from unavailable information. | Unassigned |
| 4 | Command environment | Replace the CCP without losing session definitions and restore selected definitions safely. | 1.2 |
| 5 | Scripting and automation | A script branches on system queries and command results, handles errors and restores its environment. | 1.3 |
| 6 | Automatic volume management | A named directory selects a volume safely, with fixed drives and active mappings protected. | 1.4 |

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

### 1. Finish native FAT12, FAT16 and FAT32 image storage

The 1.1 storage scope now includes native FAT12. Share path lookup,
image mapping and validation across the three FAT formats. Reuse the
drive-row cache at cold boot for native disk discovery, before restoring
assignments. Keep both TPA layouts.

- FAT12 passed fragmented floppy reads and writes on both TPA layouts,
  plus a fragmented 4 MiB hard disk read at 63 KiB.
- FAT16 and FAT32 fragmented floppy and hard disk access passed [read and write
  tests](BANKED-TPA63.md) on both TPA layouts. DUP /CREATE still needs
  contiguous free space.
- FAT12, FAT16 and FAT32 boot-disk access passed [Combo tests](BANKED-TPA63.md) on
  HD1K and HD512 with both TPA layouts. Native slices remained unchanged.
  FAT16 used the supplied partition entries on disposable IDE copies.
  FAT12 used a replacement partition on disposable IDE copies.
  Qualify CompactFlash in emulation.
- Measure performance and test full media, damaged metadata, interrupted
  writes and recovery. Verify that failed operations preserve unrelated
  files, slices and assignments.

### 2. Complete RomWBW installation and integration

- Support both standard HD1K and HD512 installation workflows and verify
  the optional offline installer in a browser. Test upgrades on existing
  Combo media with personal data and saved settings.
- Retain read-only access to the 384 KiB MD1 ROM disk on RCZ80_std.
  Retest RomWBW FAT.COM on the 62 KiB and 63 KiB builds with FAT12,
  FAT16 and FAT32 media. File transfers through FAT.COM are independent
  of native MOUNT and DUP support. Document the need to unmount images
  before changing their backing volume with FAT.COM.
- Retest native slice access and ASSIGN on the release media.
  Include storage reporting in STAT and recovery from invalid drive
  settings. Keep the wider diagnostics and recovery redesign separate.

### 3. Complete the 63 KiB transition

- Make 63 KiB (64,512 bytes) the default on qualified cpmsim and
  RomWBW targets. Keep the portable 62 KiB fallback and verify selection
  on unsupported configurations.
- Qualify applications, utilities, RSXs, BIOS calls and all supported
  storage operations on both layouts. Verify the maximum COM size,
  rejection of an oversized program, cold and warm boots and saved
  CONFIG assignments across profile changes.

### Release qualification

Run regression, installation and recovery tests on cpmsim and emulated
RC2014 as applicable. Record the exact profiles tested and disclose
that physical RC2014 testing is outside this release. Review system disk
contents, manuals, HELP, installation instructions and release notes.
Build and test release candidates from a clean checkout. Update the
website and interactive emulator with the approved release media.

See [TPA and Combo qualification](BANKED-TPA63.md) for current evidence.
Hot swapping, GPT and extended partitions remain deferred. The 1.2
command environment milestone remains separate.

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
Banked's storage subsystem.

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

**Virtual media for the RomWBW release.** Include read-only browsing of
existing FAT12, FAT16 and FAT32 folders with `MOUNT /DIR USB0:/SIGM/`. Show the names and
sizes of available disk images without changing any drive assignment.
Let DUP create a formatted blank image in an existing folder using the
selected FDF definition. Refuse to overwrite an existing file.

Qualify the workflow from the CP/M prompt. Create an image, find it in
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

**STAT paging.** Add an optional `/PAUSE` to STAT reports. On an 80×24
screen, run `STAT MEM /PAUSE` and verify that the first page stays visible
until the user continues. Count wrapped lines and leave room for the pause
prompt. Check that continuing shows every remaining line exactly once and
that quitting returns to the command prompt. Keep ordinary `STAT MEM` and
batch output uninterrupted. Document the switch in both `STAT /HELP` and
`HELP STAT`.

## System services without a release number

MMS and the shared system-information interface are required for
architectural completion. The supporting work below extends the storage
reporting and recovery facilities shipped in 1.1.

**MMS integration.** The [63 KiB source profile](../../src/banked/mms/README.md)
now links MMS and relocated XSUB. The emulator campaign covers bank access,
warm cleanup, batch input, refusal and restart on both targets. The 512 KiB
RomWBW profile requires explicit MD0 reclamation on disposable media. Reserve
8 KiB for the directory. Physical qualification, the deployment policy for
MD0 and any release assignment remain open. The shared system-information
interface is a separate item.

**Recovery console design review.** Use the existing raw console to answer
“What failed, which settings will this boot use, and what can I safely try?”
Start with a bad saved drive assignment and an unusable terminal. Show the
failed step and distinguish installed defaults from saved choices before
boot. Keep diagnostics available without the CCP, a filesystem or TCAP.
Measure the boot space cost on both splits. Persistent repairs and a general
command interpreter would require separate design decisions.

- Implement extended memory management first, giving applications and
  bundled tools a documented way to reserve space and transfer data.
  Preserve a reasonable path to future task snapshots where this adds
  no unnecessary complexity, but do not implement task switching as
  part of the memory manager. Keep a per-build
  [memory budget](BANKED-TPA63.md#memory-budget) for both TPA layouts.
- Share capacity discovery, allocation, ownership, transfer, accounting
  and reclamation. Keep hardware mapping in the platform layer.
  Verify through STAT MEM that the full spare pool is available to
  memory clients without task switching. Evaluate future snapshot
  workloads when fixing interfaces, without making them a release gate.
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
- Qualify TCAP across bank changes. Establish CCP-independent session storage
  and budget memory for the later command and storage work.

**Demonstration.** A third-party program uses extra memory without managing bank
switching, reports the same free space as STAT for an unchanged drive and
releases its resources on exit.

## Feasibility studies

These investigations carry no delivery commitment. MMS needs a verified
source of memory on RomWBW. Reclaiming RAM disk banks is one candidate.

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

Study whether BetterCP/M can temporarily reconfigure the running HBIOS
at cold boot to reclaim RAM disk banks for extended memory and task
switching without rebuilding or reflashing RomWBW. This is a feasibility
study only and does not gate 1.1.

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

### Dynamic CPX 2.0

Restore dynamically loadable command packages. Banked 1.1 has a fixed
CCP and an informational `CPX LIST`. Implement startup loading, runtime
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

The operating system preserves the environment. Each CCP determines how to
interpret it. Integrate variables, aliases, ordered collections, protection,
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

Provide nested IF–THEN–ELSE, compound conditions, string and numeric comparisons,
command results, parameterized system queries, error handling and explicit
environment preservation and restoration.

**[Optional nested shells](../user/SHELLS.md).** The evaluation profile
uses one RSX for up to three sequential shells. A menu can run a file
selector, return to it after a full-TPA command and resume the menu on
exit. Preserve queued commands, expose pause and wake, and recover to
ordinary input after an abandoned return. The SDK examples are separate
from the full-screen file manager study.

**Optional support for program return codes.** Consider CP/M Plus BDOS
Function 108 for 1.3 if enough bundled utilities can report meaningful
results to scripts. This is not a release requirement. Distinguish failures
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

## 1.6 — TED, HELP and terminal services

Expand TED with larger documents, multiple buffers, undo and redo, split views
and a persistent clipboard.

Build out HELP as a browsable Banked reference. Provide a subject index
and direct command lookup. Cover resident commands, utilities, named
directories, startup and recovery. Give each command its syntax, options,
worked examples using the shipped disks, common errors and related topics.
Explain differences from Standard where they affect the user's task.
Keep quick help concise and use the full topic for examples and explanations.
Check that every index entry and cross-reference resolves on the release media.

**Demonstration.** From LAB, browse from the memory topic to STAT, find
`STAT MEM /PAUSE` and follow a related link to RSX. Confirm that direct
`HELP STAT` reaches the same topic.

Expand TCAP coverage and limited-terminal support. Pop-up help requiring
application suspension and the [virtual console service](#virtual-consoles-as-a-system-service)
remains conditional on the deferred task switching feasibility study;
it is not a release requirement. The cooperative [popup and screen-region
study](#popup-windows-and-screen-region-management--feasibility-study) below
is distinct from that deferred work.

**Demonstration.** Switch TED buffers, preserving text and cursor position,
and consult HELP independently at the command prompt.

### Popup windows and screen-region management — feasibility study

Approved for separate investigation 26 December 2026. Explore an optional
TCAP-integrated service for cooperating applications, using extended memory
through MMS where appropriate, without requiring multiple virtual monitors,
task switching or application suspension. Keep full 63 KiB TPA on cpmsim and
RomWBW and retain the 62 KiB fallback. This is additional roadmap scope,
not an assigned 1.6 deliverable or new completion criterion.

- Provide rectangular screen regions with defined bounds, ownership,
  coordinate-relative drawing, clipping, cursor and scrolling behavior.
  Investigate reserving or protecting regions (such as a menu bar, status
  line or adjacent panel) against inadvertent writes by other cooperating
  regions; define which output paths honor the restriction. Do not present
  visual clipping or ownership as an operating-system security guarantee
  against arbitrary legacy code or direct device output.
- Explore nested modal popup windows, borders, dialogs, drop-down and
  cascading menus, input focus, and preservation/restoration of the
  underlying text, attributes, cursor and terminal state. Define overlap,
  z-order, close/abort behavior and redraw; consider distinct scrolling
  panes without implying simultaneous application execution.
- Compare application-maintained redraw, native readable-display backends,
  and a bounded logical screen or shadow model for write-only serial
  terminals. A terminal cursor-save operation is not equivalent to saving
  screen contents. Use the existing TCAP/personality and character-device
  ownership boundaries and keep plain console/recovery available when
  capability, screen geometry or free memory is insufficient. Do not
  assume an existing whole-screen readback or bank-safe provider.
- Compare library, optional RSX and shared banked-service approaches;
  measure actual linked placement, common/resident allocation, MMS
  object costs, latency, repaint traffic and maximum COM capacity.
  No extra mandatory bank or core change is authorized by this study.
- Demonstrate a real guest application defining protected menu/status
  regions and a scrolling content region, opening and closing overlapping
  popups and navigating a drop-down menu. Exercise keyboard focus,
  restoration of underlying cells and attributes, clipping and protected
  region behavior. Verify by screen replay on both 63/62 KiB profiles of
  cpmsim and RomWBW, including limited terminals, insufficient memory,
  cancellation, ordinary console recovery and the actual maximum COM
  program with the service active. Provide a visually convincing demo
  and reproducible evidence, not just a host mockup.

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
activity. Resolve the naming conflict with MONITOR.COM, which already
switches the Banked console between BASIC and ANSI modes.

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
completion order, move the MMS work, or make every additional facility a
gate for architectural or distribution completion. Existing milestone
assignments below remain in force. Additional work has no assigned release
number until dependencies, design, costs and acceptance evidence have been
reviewed. Applications and optional extensions may be delivered independently.

### Coverage of the original Z-System comparison

All 19 entries in Part Two of the released Banked 1.1 comparison
("Where Z-System is still ahead") are in scope. The crosswalk below makes
each explicit; the detailed requirements follow for unassigned work.
This is a scope confirmation, not a claim that any feature has shipped.

| Z-System capability | Banked delivery |
| --- | --- |
| Dynamically loadable resident command packages (RCP) | 1.2 dynamic CPX 2.0 |
| Flow command packages (FCP) | 1.3 flow control; study the need for independently loadable flow commands without committing to the Z-System package ABI |
| Advanced parameterized aliases (ARUNZ) | 1.2 command environment |
| Recursive and compound aliases | 1.2 bounded nesting and cycle detection; 1.3 compound flows |
| Advanced scripting (ZEX) | 1.3 scripting, branching on queries and results, error handling and recovery |
| Extended command processor (ECP) | Configurable extended command resolution; unassigned |
| Automatic execution from command libraries (LX) | Executable command libraries; unassigned |
| Installable command-error handlers | Unassigned |
| Nestable interactive shells | 1.3 optional sequential shells with three levels |
| Programmable file-management shells | Study alongside 1.7 file management; unassigned |
| User-defined interactive menus | Unassigned |
| Disk-persistent, searchable command history | 1.2 raw submitted-command history and prefix recall; disk persistence and broader search unassigned |
| Dynamically loaded I/O packages (IOP) | Loadable console and device I/O services; investigate dynamic activation and removal; unassigned |
| Keyboard macros | Independent optional extensions, subject to I/O hooks and qualification; unassigned |
| Console output redirection and recording | Loadable console and device I/O services; unassigned |
| Password-protected named directories | Directory protection; retain canonical drive/user security and one administrator authentication mechanism (not separate directory passwords); unassigned |
| Wheel-byte privilege convention | Support the application-visible wheel byte and privilege query as part of the existing protection/authentication architecture, with enforcement below the CCP; unassigned |
| Shared application environment | 1.2 command environment and shared system-information services, including variables, protected definitions, location and environment stacks and replacement-CCP access |
| Extensive ecosystem of integrated applications | 1.5–1.8 and independent application releases; richer full-screen tools, bank-safe TCAP and cross-linked HELP |

### Additional productivity capabilities — release unassigned

- **Extended command resolution (ECP).** Provide a documented, configurable
  fallback invoked when an ordinary command cannot be resolved by the
  installed command processor. An explicitly selected handler may interpret
  the original command, expand a definition or resolve it through an
  alternate source. This is not replacement of the CCP itself and does
  not change the existing CPX or replacement-CCP decisions. Determine the
  invocation contract, bypass, fallthrough, failed-handler behavior and
  bounded redispatch so recursive failures cannot wedge the prompt.
- **File association and execution service.** Adopted for feasibility study
  on 26 December 2026. Investigate one documented, configurable service for
  directly executable script extensions and application-associated files.
  Preserve ordinary native COM resolution and explicit SUBMIT invocation;
  enable directly invoking existing SUB files and, when the script processor
  is available, ZEX files, without requiring a per-file alias. Investigate
  both explicit extensions and extensionless invocation, for example opening
  LETTER.WS in WordStar by entering LETTER.WS or, when unambiguous and no
  ordinary command matches, LETTER. Allow user-defined associations with
  configurable command templates and argument passing. Distinguish executable
  search paths from document locations and define deterministic precedence,
  explicit qualifiers, ambiguity, canonical file identity, caller context,
  missing handlers, cancellation, configuration scope and recovery. Make
  resolution available to independent CCPs, menus, shells, file managers and
  applications without hard-coding a particular editor into them. Study ECP
  integration and optional use of MMS, comparing alternatives and actual
  placement costs rather than presuming either is ready or required. Run the
  resolver and target sequentially and demonstrate the full advertised 63 KiB
  TPA (and 62 KiB fallback) on cpmsim and RomWBW. No ABI, format, syntax,
  default precedence beyond preserving existing ordinary commands, mandatory
  extra bank, or release assignment is approved by this scope decision.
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
- **Nestable interactive shells.** Provide a way for an interactive program
  to submit commands through the CCP and be automatically reinvoked when
  that work completes. Support nesting, explicit exit to the previous shell,
  cancellation, clean recovery and shell-private state as required. This
  is a sequential command-environment facility, not task switching or
  application suspension, and does not commit to implementing the deferred
  virtual-console or task-switching studies. Evaluate an interface suitable
  for independent shells without requiring the default CCP to implement
  every user interface.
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
requested command is not found. Study invoking existing SUB files and ZEX
scripts directly, and opening an associated document from the prompt and an
independent application using the same configuration. Capture a build log through an optional
I/O service. Verify clean returns, nesting limits, cancellation, protection,
failed allocation, missing or corrupt files, raw recovery, unchanged
session where appropriate, and the maximum-size COM program with optional
facilities active. Document commands and public interfaces so independent
applications can participate. Compare workflows and measured overhead
with Banked 1.1 and the relevant Z-System facilities.

Historical reference: [ZCPR 3.3 User's Guide](https://gaby.de/ftp/pub/cpm/znode51/specials/manuals/zcpr3.pdf),
[Z3PLUS User's Manual](https://manualzilla.com/doc/6919195/z3plus-user-s-manual)
and [Z-System User's Guide](https://oldcomputers-ddns.org/public/pub/manuals/zcpr/zsystem_users_guide.pdf).
