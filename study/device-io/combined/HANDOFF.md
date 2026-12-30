# PR 98 integrated driver remediation

Developer qualification, 30 December 2026. Hold merge and publication. Independent Engineering Assurance should review the combined images as a separate baseline from the original printer corrective.

**127 developer boots passed across six integrated profiles.** The 79 original scenarios and 48 additional scenarios cover 56 cpmsim and 71 RomWBW boots. The combined revision is ready for independent review. Merge and publication remain on hold.

## Engineering Assurance checklist reconciled on 30 December

The review target stays at `13895656c2d23d1512d3ec1aa6d3955ba9464754` in DriverQualification. Later evidence changes under study/device-io/combined do not change the submitted code or disk images. Engineering Assurance closed EA-98-01 at 8b11d566 on four BASIC profiles. Its verdict does not extend to combined operation. The remediation kit SHA-256 is `751ee28b8b226c18b72df49cc09525536bc1724a5fdd835b27eafdce29c5fec1`.

Private comparisons used `git merge-tree --write-tree f4a66c59 8b11d566` and `git merge-tree --write-tree f4a66c59 13895656`. They returned trees `94fa132b68e6a1d6d927caf2fb36b922d11154df` and `cbcc7360f3047b64d9e2dfcb53390b954700f21c`. No branch was merged.

| Combined profile | Old intersections including BIOS | Final BIOS last byte | Direct ranges checked | First boots | Additional boots | Developer result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| cpmsim 62K | 423 bytes | 07BCh | 96 | 14 | 4 | PASS |
| cpmsim 63K | 425 bytes | 07BEh | 100 | 15 | 4 | PASS |
| cpmsim 63K TCAP | 618 bytes projected | 07BEh | 100 | 15 | 4 | PASS |
| RomWBW 62K | 423 bytes | 07BCh | 96 | 11 | 12 | PASS |
| RomWBW 63K | 419 bytes | 07B8h | 98 | 12 | 12 | PASS |
| RomWBW 63K TCAP | 612 bytes projected | 07B8h | 98 | 12 | 12 | PASS |

The earlier 400 and 593 byte counts excluded shared BIOS code. The old BIOS extended into observation at 07C4h by 23, 25 or 19 bytes. Moving the LIST status check out of line shortened the BIOS by 30 bytes. The final direct ranges have zero intersections. The checker verifies their stored hashes, prompt and sector exclusions and compares the memory plan, RSX and critical components with the matched resolver controls. It does not prove the absence of all runtime writes. The control maps and the previous driver maps show no extra bank. The BIOS size fell from 475 to 445 bytes at 62K, from 477 to 447 on cpmsim 63K and from 471 to 441 on RomWBW 63K. Fixed MMS reserves 512 bytes including padding on 63K, leaving 122,240 free bytes on cpmsim and 244,992 on RomWBW. The 62K fallback retains 63,488 COM bytes. The integrated 63K builds retain 64,512.

The RSX resident code grew from 2,044 to 2,048 bytes on plain profiles and 2,047 with TCAP. BASIC retains the padding byte before MATCH at 165Fh. TCAP calls MATCH at 165Eh. Both call the name verifier once at 61B0h and register through 61E8h and 61EBh. The two additional TCAP controls built without ECP and associations. These are staging and byte checks only. See [layout.txt](supplement/layout.txt) and [the earlier comparisons](supplement/first).

The [additional runs](supplement/evidence) include a deliberately self-replacing resolver on disposable media. Each of two misses invokes it once, returns to the prompt, then runs a driver write, VER /V and a maximum COM. The ordinary resolver remains intact in all other runs. The CPX suite checks the delivered monitor, protected and oversized GET, a missing disk block, application memory round trips, unload and reconstruction. The delayed-prefix test reuses the supplied fixture. The traced managed run checks 214 receipts, 200 credits and ordered output. The RomWBW fault tests cover refusal before and after binding, recovery, SIO overruns and bursts with and without CTCH, interrupt acknowledgement, absent timer and clock service. The three original RomWBW CPX runs timed out waiting for A0:INFO during startup. Their [timeout excerpts](supplement/first) are retained. Only host wait bounds changed for the rerun. The owner paused an intermediate run. All three CPX tests restarted on fresh disposable media and passed in full. Interrupted runs are excluded. Earlier rejected retry-counter traces are retained there too. Counts exclude timeouts, negative controls and the separate replay.

Run `python3 -B study/device-io/combined/supplement/verify.py` to check the additional saved results. For fresh tests, use the first campaign's environment and run `bash "$D/supplement/run.sh" "$OUT" "$KIT"` after the main build and preparation described below. See [input digests](supplement/inputs.sha256). These tests apply the same placement, recovery policy and delegated qualification method. No new product or release decision was made. Independent assessment of the integrated revision is outstanding.

## Source and scope

Start at [PR 98 corrective 8b11d566](https://github.com/CPMArchives/BetterCPM-Banked/commit/8b11d566808b305fda0f97178f3f987c598582ee). Use the local corrective `13895656` on branch `fix/ea98-integration`. This record includes later test evidence for the same binaries. The build exports [Banked main f4a66c59](https://github.com/CPMArchives/BetterCPM-Banked/commit/f4a66c59be1e3c811e97d641c0565509961434fb) and overlays only the driver sources and two driver tools. It enables shells, ECP and file associations, then stages a second pair of 63K builds with TCAP. No repository merge is involved.

Before remediation the four plain builds stopped at ECP reply placement. Excluding the shared BIOS, thirteen intersections occupied 400 bytes. TCAP had sixteen projected intersections covering 593 bytes and attempted to install CHECKFILE twice. A smaller TPA did not resolve the overlaps.

The optional driver builder now shares the existing 7C00h raw record scratch with the synchronous 512-byte deblocker. The linear 63K adapter invalidates the clean cache before raw reads. HBIOS invalidates on physical I/O and excludes the bootstrap unit from cache admission. Linear 62K has no such cache. Build checks examine the BIOS size and buffer instructions and adapter paths. LIST recovery occupies 0E00h–0FFFh, the FIFO starts at 1077h, routing at 17C0h and control at 1898h. TCAP reuses its verified name check.

A trial retry counter at 6DECh linked but failed delayed completion and busy tests. The writer remains unidentified. The final counter at 0FEDh is inside the reclaimed sector area. See the two unnumbered [review](../../../docs/engineering/decisions/pending/2026-12-30-banked-driver-integration-check.md) and [placement](../../../docs/engineering/decisions/pending/2026-12-30-banked-driver-sector-and-session-layout.md) candidates.

## Original 79 boot scenarios

| Emulator | 62K plain | 63K plain | 63K TCAP | 63K resident MMS |
| --- | ---: | ---: | ---: | ---: |
| cpmsim | 14 | 15 | 15 | 512 of 512 bytes |
| RomWBW under RC2014 | 11 | 12 | 12 | 506 of 512 bytes |

All 79 original scenarios passed in developer testing, 44 on cpmsim and 35 on RomWBW. A fresh build in the qualification clone reproduced all six system images, nine provider images and six maps byte for byte. A separate cpmsim TCAP replay covered 15 scenarios and is excluded from the count.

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

Recommend independent requalification of this integrated revision before updating the PR. The original PR corrective remains a separate review target. No merge, publication or risk acceptance is authorized. The shared register URL failed DNS resolution from the runner. The repository validator checked 23 pending records locally against 1,122 family IDs retrieved through GitHub at register blob `6b1370f9d1f95e842849e20b729c01b7eb48afdc`. Seven decision workflow tests passed and one was skipped. Both new records are pending central consolidation.
