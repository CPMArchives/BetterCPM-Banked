# Nested shell feasibility — BetterCP/M Banked 1.1

25 December 2026. Isolated experiment; the released operating system, not
a patched CCP, is the execution target. This is not production qualification.

## Method

Two independent transients, MENU and FILES, act as deterministic shell
frontends rather than interactive menus. They request a protected frame
from an optional private experimental BRSX 4 service (XSHL) using only the
documented Function 182 lookup and one-byte E input. Each frame stores a
16-byte distinct test pattern and the depth is one byte. Code is 96 bytes,
mutable data used is 65 of the 128 workspace bytes, carrier is 512 bytes,
and the loader reserves one 768-byte large-leaf allocation and one
admission slot in existing bank 2. No new bank or common-memory allocation
is requested; no reduction in TPA is requested.

MENU creates one standard A0:$$$.SUB record to invoke FILES. FILES
creates two reverse-order records to run the maximum-size COM and to
invoke FILES R. CCP consumes the queue without host interaction. FILES R
verifies the entire child frame and pops it, then creates one record
to invoke MENU R. MENU R verifies every byte of its frame and pops it.
GUARD checks push/pop to four frames, order, overflow, underflow and
wrong-tag refusal. It runs before and after the nested sequence. The
runner checks the release VER /V report before and after, the release
maximum COM's pass marker, the exact order of the nested output,
and the success of loading/unloading the optional service. No host
command is supplied within the nested sequence.

The 62 KiB cpmsim factory calls its maximum COM BIG; the 62 KiB RomWBW
fallback calls it MAX62. For the latter install FILE62.COM under the
guest name FILES.COM.

  - cpmsim 63 KiB: PASS.
  - cpmsim 62 KiB: PASS.
  - RomWBW RC2014 63 KiB: PASS.
  - RomWBW RC2014 62 KiB forced fallback: PASS.

The test uses the release's existing protected service and the ordinary
disk-backed SUBMIT queue. It does not test a permanent shell-aware CCP
input hook, command acquisition precedence over shell return, abort
handling, user/drive changes, active SUBMIT streams, malformed frame
recovery, service removal while a shell is active, timing, arbitrary
shell programs, physical hardware or concurrent task execution. An
unknown command can abort the SUBMIT stream; therefore the queue
workaround is not proposed as the production shell mechanism.
The first leaf prototype incorrectly assumed DE rather than E was the
documented service argument; both guests refused the guard sequence.
The corrected prototype encodes tag and operation in E's two nibbles.
Some emulator boot-input timing attempts also failed before guest tests;
those are harness failures, not shell qualification results.

## Proposed production architecture (not approved)

Add an explicit command-acquisition hook at the CCP boundary, after
higher-priority queued commands and SUBMIT and before keyboard input.
Keep shell identity, launch DU, resume metadata and a bounded state
descriptor in protected memory independently of the CCP. Use explicit
push/pop, lookup, state access, inhibit and emergency unwind contracts
with versioned status, validation and a root-prompt escape. Shell
continuation is not SUBMIT. Preserve the existing command environment,
full advertised TPA and ordinary COM return semantics. Choose frame
sizes and automatic-reentry rules only after measuring actual free
runtime memory; do not infer availability from overlapping slot budgets.
Test integration with pending commands, nested batches, errors and
warm/cold boot before any production decision. Existing leaf providers
are optional trusted routines, not unrestricted executors or a
security boundary.

Bank switching permits larger optional shell-owned state, immutable
menu/file index and executable caches using the future MMS, and
context-scoped environment overlays. Do not reserve extra banks by
default or confuse state reconstitution with arbitrary suspended
execution. Genuine preserved program stacks/registers or separate
virtual consoles await the separately scoped task-switching work.

## Reproduce

Prepare a fixture root with a checkout of BetterCPM-Banked at
9d3dea7fee4802bfd3d4ce8ceeb56b223d4b5eb6 named repo, the unpacked 1.1
cpmsim and Standalone release kits under their package names, stock
RCZ80_std.rom from RomWBW 3.6.0 and bin/{cpmsim,rc2014-usb,z80asm,cpmcp}.
Build the cpmsim simulator from the kit source with the release
launcher flags, rc2014-usb using repo/tools/rc2014/build-usb.sh
(EmulatorKit b145b9003d94af73f92cca7f73c0ab1c6be6951d),
Udo Munk z80asm (z80pack 91fd28eb04e675c2127df88ed3f40675e15282e2),
and cpmtools (e534e20c15973a9559e981efb498a102020e5db7).
Verify downloaded release-kit SHA256SUMS. Use a fresh separate work
directory and copy these fixture sources, run.py, build.sh and diskdefs
there. Set SHELL_LAB to the absolute fixture root.

```sh
sh build.sh
python3 run.py cpmsim 63
python3 run.py cpmsim 62
python3 run.py romwbw 63
python3 run.py romwbw 62
```

No production media is modified. The terminal log files in this
directory contain the captured outputs from successful attempts, with
carriage returns normalized and nonprintable bytes escaped.

Fixture SHA-256:
2a9c278a8b2ded648eb5dafc3883ae5750eab44667150cb98c2c569689396c73  SHSTACK.RSX
ab9efaf4cb7f4dcf089a366aa0df2c44cc6838aee8b4a50d0857c7562903ee56  MENU.COM
1ea77a016bb49fedfbae19358724683e56c51c86d4aef7e6d6c50b26ef54a55d  FILES.COM
77fc81393d6f3df89db477ad818345fd2d14eeb3ebf7f7a058e735538c4c9723  FILE62.COM
1cfb5403e9ec18e4c0eb4de99f166a3596d0f384ec11590b2f6c3f2695cb799e  GUARD.COM
d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb  RCZ80_std.rom
6ec462b355211e7f0c541871f289435dfb4b2db13a1dfdae800b017ffa714212  BetterCPM-Banked-1.1-cpmsim/factory/62/drivea.dsk
1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44  BetterCPM-Banked-1.1-cpmsim/factory/63/drivea.dsk
0db9054dfc6a7d6a00f845f484ad8ac1354594399c3c1cc52578eac83c41909f  BetterCPM-Banked-1.1-Standalone/Banked-Boot.img
