# PR 98 integrated driver remediation

Developer qualification, 30 December 2026. Hold merge and publication. Independent Engineering Assurance should review the combined images as a separate baseline from the original printer corrective.

## Source and scope

Start at [PR 98 corrective 8b11d566](https://github.com/CPMArchives/BetterCPM-Banked/commit/8b11d566808b305fda0f97178f3f987c598582ee). Use the revision containing this report on branch `fix/ea98-integration`. The build exports [Banked main f4a66c59](https://github.com/CPMArchives/BetterCPM-Banked/commit/f4a66c59be1e3c811e97d641c0565509961434fb) and overlays only the driver sources and two driver tools. It enables shells, ECP and file associations, then stages a second pair of 63K builds with TCAP. No repository merge is involved.

Before remediation the four plain builds stopped at ECP reply placement. Thirteen intersections occupied 400 bytes. TCAP had sixteen intersections covering 593 bytes and attempted to install CHECKFILE twice. A smaller TPA did not resolve the overlaps.

The optional driver builder now shares the existing 7C00h raw record scratch with the synchronous 512-byte deblocker. The linear 63K adapter invalidates the clean cache before raw reads. HBIOS invalidates on physical I/O and excludes the bootstrap unit from cache admission. Linear 62K has no such cache. Build checks examine the BIOS size and buffer instructions and adapter paths. LIST recovery occupies 0E00h–0FFFh, the FIFO starts at 1077h, routing at 17C0h and control at 1898h. TCAP reuses its verified name check.

A trial retry counter at 6DECh linked but failed delayed completion and busy tests. The writer remains unidentified. The final counter at 0FEDh is inside the reclaimed sector area. See the two unnumbered [review](../../../docs/engineering/decisions/pending/2026-12-30-banked-driver-integration-check.md) and [placement](../../../docs/engineering/decisions/pending/2026-12-30-banked-driver-sector-and-session-layout.md) candidates.

## Tests and evidence

| Emulator | 62K plain | 63K plain | 63K TCAP | 63K resident MMS |
| --- | ---: | ---: | ---: | ---: |
| cpmsim | 14 | 15 | 15 | 512 of 512 bytes |
| RomWBW under RC2014 | 11 | 12 | 12 | 506 of 512 bytes |

All 79 scenarios passed in developer testing, 44 on cpmsim and 35 on RomWBW. A fresh build in the qualification clone reproduced all six system images, nine provider images and six maps byte for byte. A separate cpmsim TCAP replay covered 15 scenarios and is excluded from the count.

Counts are separate boot scenarios. The 62K fallback runs without the fixed MMS module. TCAP coverage is 63K only. Inspect [image digests](results/images.sha256), the six new.json maps and the [plain](results/base/logs) and [TCAP](results/tc/logs) transcripts. Logs omit temporary association directory names. Base image hashes identify the inputs before test files and probes are added.

- **core and disk1** exercise driver selection, unload and reuse, seven cumulative admissions, refusal of the eighth and continued service, maximum COM loading, DRI PIP, DUMP and ASM. Seven admissions do not imply seven simultaneous drivers.
- **disk1** also uses PIP binary mode across 137 records per file with embedded EOF bytes. With drivers loaded it interleaves ECP dispatch through a ZEX association, GET, VER /V and routing checks. It compares both sources and three copies byte for byte after the run.
- **cache** runs the 63K adapters in transient memory with counted device stubs. It checks a hit, a raw read into the shared buffer, a forced miss, failed raw and ordinary reads and successful recovery. The live checker compares the original adapter bytes against each applicable boot image, including the same RomWBW adapter at 62K. This isolates cache logic from physical device behavior.
- **assoc** covers cross-directory resolution, nested shell return, SUBMIT, PATH, missing handlers, cancellation and stale state. Fault tests interrupt writes and check caller context and successful retry. cpmsim covers 1A through 3A and 1R through 3R. RomWBW samples 3A. Earlier fault injection locations now contain driver code. The revised fixture checks and replaces a raw keyboard reader on disposable fault disks only. These tests exclude LIST. All printer scenarios use intact code.
- **pending, recovery, queue and boundary** cover delayed and unresolved output, 200 ordered managed bytes, bounded busy handling, ordinary typeahead and automatic Skip on the eighth queued key. Raw intervention uses Ctrl-] followed by R or S. RomWBW timing traces place an ordinary S or R between the first two prompt characters. **cancel** checks zero extra bytes on Skip and one on Retry after three failures. **sio, irq and port** exercise platform I/O models.
- **display** selects and queries ANSI, VT52, DEC and Basic, then checks output and clock service after each change.

## Reproduction

Use the prerequisites in the [driver notes](../README.md). Supply absolute paths for KIT (extracted 1.0.3 inputs), OUT (absent directory), DRI (stock SUBMIT.COM, SHA-256 `58c1bffcd07a52e37939de20ce4799be92018a28846351928f4631ecebd27a5c`), EMULATORKIT (with b145b9003d94af73f92cca7f73c0ab1c6be6951d) and DRIVER_LAB (PlatformLab with Banked-linear/cpmsim and RC2014 ROM and rc2014-usb). Use Bash with Python assertions enabled. From the repository root run

```bash
set -eu
D=study/device-io/combined
python3 -B "$D/check.py"
bash "$D/build.sh" "$KIT" "$OUT"
bash "$D/prepare.sh" "$OUT" "$KIT" "$DRI"
export DRIVER_LAB
export DRIVER_SIO_SIM="$OUT/sio" DRIVER_FAULT_SIM="$OUT/fault" DRIVER_TIMING_SIM="$OUT/timing"
bash tools/rc2014/build-usb.sh "$EMULATORKIT" "$DRIVER_SIO_SIM" --sio-panel
bash tools/rc2014/build-usb.sh "$EMULATORKIT" "$DRIVER_FAULT_SIM" --driver-faults
bash tools/rc2014/build-usb.sh "$EMULATORKIT" "$DRIVER_TIMING_SIM" --driver-timing
for machine in cpmsim romwbw; do
    bash "$D/test.sh" "$OUT" base "$machine" 62
    bash "$D/test.sh" "$OUT" base "$machine" 63
    bash "$D/test.sh" "$OUT" tc "$machine" 63
done
python3 -B "$D/check.py" "$OUT"
python3 -B "$D/collect.py" "$OUT" "$OUT/packet"
diff "$D/results/images.sha256" "$OUT/packet/images.sha256"
```

The first check inspects archived evidence only. The live check reads built media. Independent reviewers should rebuild and exercise the cache handoff, especially read after raw access, failed reads and partial-sector writes. Sharing assumes one synchronous caller and no outstanding dirty writes. Larger sectors, asynchronous or reentrant storage and physical peripherals remain outside this qualification. Automatic Skip can still lose intended output under the approved eight-key policy. Recheck the composition if main advances.

## Disposition

Recommend independent requalification of this integrated revision before updating the PR. The original PR corrective remains a separate review target. No merge, publication or risk acceptance is authorized. The shared register URL failed DNS resolution from the runner. The repository validator checked 23 pending records locally against 1,122 family IDs retrieved through GitHub. Both new records are pending central consolidation.
