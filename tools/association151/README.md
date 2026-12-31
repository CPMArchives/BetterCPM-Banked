# Banked 1.5.1 association maintenance qualification

Run from repository root with Python assertions enabled, `PYTHONPATH=tools`,
`z80asm`, cpmtools and native emulator build tools. All runners copy media into
fresh temporary directories. Never use live disks. The incident fixtures and
observer build method derive from PR #148; they contain no 1.6 guest code.

Build from the released 1.5 tag plus this correction:

```sh
bash tools/ccp15/build.sh INPUT_KIT BUILD
```

`INPUT_KIT` is the same pinned seed used by the released builder. `BUILD` must
be fresh and outside the checkout. The builder emits eight profiles and 20
composed images. Keep matching host, CCP, B2 SYS/BAK and provider images together.
No release upload or publication is performed.

Put the published 1.5 cpmsim, Standalone and Standalone-MMS ZIPs and SHA256SUMS
in `RELEASED`. Verify and extract 13 image inputs, then independently reassemble
all corrected profiles, check installed CCP/B2 checksums and compare common/MMS
bytes with released media:

```sh
python3 -B tools/association151/media.py RELEASED
python3 -B tools/association151/layout.py BUILD/profiles BUILD/composed RELEASED
```

Build host-only observers using matching cpmsim and RC2014 sources. Use fresh
output paths without spaces. For RC2014, existing object files/libraries must
match the native build; the script reads the literal link recipe from Makefile.
The observers read all 512 association bytes at input, file and return boundaries.
They also record the six retained jump bytes immediately above the new input
buffer. Full-input cases compare those bytes exactly on all eight profiles.
They never modify guest memory or inject interrupts. Their per-instruction
execution is unsuitable for timing claims.

```sh
python3 -B tools/association151/observe.py CP_SOURCE CP_OBSERVER_BUILD
python3 -B tools/association151/observe.py RC_SOURCE RC_OBSERVER_BUILD rc
```

Run the input campaign with ordinary executables, the stock ROM and observer
executables. The last argument must be fresh. The checker fails on missing cases,
unmet prompt/file/count expectations or unexpected overlay instruction changes.
Saved drive/user bytes must remain intact. Only the queue flag may clear during restoration in the synthetic S input
fixture; its other state bytes remain checked exactly.
Cancellation types eight characters, clears them with Ctrl-U, then sends Ctrl-C
on the empty line, following the existing BDOS contract. Ordinary input is paced to respect the existing finite UART.

```sh
python3 -Bu tools/association151/campaign.py BUILD/composed CP RC ROM CP_OBSERVER RC_OBSERVER INPUT_RUNS
python3 -B tools/association151/check.py INPUT_RUNS
```

The synthetic S input case does not itself submit a queue. `queue.py`, included
in the campaign, separately runs native SUBMIT and a cooperating queue writer
that reads 255 characters before publication or interruption. It checks command
execution, rollback before/after close, absence of both temporary queue names,
original drive/user through WHOAMI and a subsequent VER command. Cross-drive
input uses a disposable second medium and checks return to A4.

Replay the existing release fixtures for reader selection/refusal, CPX state,
seven RSX admissions, COM boundaries, MMS and driver coexistence:

```sh
python3 -Bu tools/association151/regress.py BUILD/composed BUILD/profiles RUNTIME AUX_RUNTIME REGRESSION
```

`RUNTIME` contains `Banked-linear/cpmsim` and the native `RC2014/rc2014-usb` plus
`RCZ80_std.rom`. `AUX_RUNTIME` supplies the legacy cpmsim executable whose AUX
FIFO path literals match `study/device-io/private_aux.py`; the existing fixture
patches only those host paths on a disposable copy. It does not patch guest code.
The regression campaign runs serially and stops on the first failure. It checks
behavior, not timing or physical hardware. Existing release limitations remain
outside the scope of this maintenance correction.

The retained SHLL continuation is checked by `layout.py` against the staged
binding and actual installed overlay. Run ordinary SHLL execution after input
on all eight corrected profiles at counts 0, 8 and 255:

```sh
python3 -Bu tools/association151/shell.py BUILD/composed CP RC ROM SHELL_RUNS
```

This preflights the corrected binding before boot, verifies returned input and
an application sentinel, executes ECHO through SHRUN and queries the restored A4
context. The old initial campaign omitted this retained caller and is explicitly
superseded. Use the corrected image catalog; never substitute the old results.

The separate [package recipes](packages/README.md) cover matching release ZIPs,
launchers/SDK, selectors, native installs/upgrades and offline HTML installers.
After every campaign completes, `packages/check.py WORKSPACE` requires exact
expected case sets, all PASS, matching image/source/archive hashes, a standalone
reader output line and completion of all 38 retained regressions. The checker
emits an aggregate JSON report. Passing it does not waive central decision intake
or confer merge/publication authority.
