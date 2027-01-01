# Banked 1.5.2 candidate qualification

The six [candidate ZIPs](evidence/banked-1.5.2/package-SHA256SUMS) were built
at [1ecec959](https://github.com/CPMArchives/BetterCPM-Banked/commit/1ecec959d5ec92bd44ffeb64607a83029c8b5fbd).
Later test and evidence commits are outside the packages. The
[provenance](evidence/banked-1.5.2/package-provenance.json) identifies the
stock ROM, template manifest and individual disk images. The product
and package inputs remain pinned to that revision.

## Independent assurance and release status

A fresh independent Codex reviewer [supported integration](evidence/banked-1.5.2/independent-review.md)
after reviewing b6c39f85 and independently building from 1ecec959. All 20
images, six ZIPs, SHA256SUMS and provenance matched. The reviewer also
verified the installer payloads, original and retained logs and all eight
direct live guest boots. The full private emulator, Chromium and installation
campaigns below were run by the implementer. This review does not constitute
human sign-off or establish hardware timing.

The reviewer identified unescaped periods in version patterns used by
terminal tests. Commit f5cea830 escapes the separators. The stricter check
matched all 55 retained VER replies in the affected 44 transcripts. The
qualification summary remained byte-identical. No package changed.

The [source decision](https://github.com/CPMArchives/BetterCPM-Banked/blob/1ecec959d5ec92bd44ffeb64607a83029c8b5fbd/docs/engineering/decisions/pending/2027-01-01-banked152-release-identity.md)
was admitted as [EDR-1176](https://github.com/CPMArchives/BetterCPM/blob/f0967b32db6ba7c465c3440891725622338137dd/docs/engineering/decisions/accepted/EDR-1176.md)
in [BetterCPM #855](https://github.com/CPMArchives/BetterCPM/pull/855).
The register retains the original Unassessed field and cites the independent
review separately. After removal of the Banked pending record, both strict
release checks passed with 1,176 records and no pending decisions on the
candidate branch, Standard main, Standard 1.x or Banked main. Rechecking
all six ZIP hashes and the aggregate qualification evidence reproduced the
recorded results. The maintenance correction is ready for owner approval.
Merging and publishing each require explicit approval. No tag, release
upload or public site change is included.

## Why startup said 1.4

The USB build changed the old source version to 1.4 in several files. The
release builder supplied a different version to VER. Both the packaged and
browser disks contained the resulting guest strings. The introductory browser
demo clears the startup text before showing VER, so verifying that demo alone
missed the error.

The shared product version now feeds the console before legacy substitutions,
INFO, both forms of VER, STAT MEM, BANKED.TXT and package generation. The
RomWBW console now names the platform. Utility and core versions remain
independent. The new test reads both guest messages before issuing VER and
rejects a stale or absent line even when a later VER is correct.

## Scope of the binary change

Two builds produced identical images, six identical ZIPs, checksums and
provenance. A replay blocked on cloud-backed seed files was set aside. The
completed replay used a local seed copy and a clean checkout of the pinned
commit. All 20 [catalogued images](../../packaging/banked-1.5.2/qualified-images.json)
were compared against the matching 1.5.1 catalog hashes.

The [comparison](evidence/banked-1.5.2/image-comparison.json) shows that only
the fixed-width label changed within the console. Boot and recovery metadata
also change with system checksums. All component positions and sizes match.
Exactly five CP/M files differ on each image, BANKED.TXT, INFO.COM, RCP.CPX,
STAT.COM and VER.COM. The installed CCP and B2 files are unchanged.

EDR-1173 remains in force. Bank 0 input occupies 245Ch through 255Ch, separate
from the association overlay at 1C00h through 1DFFh, pending state at 255Dh
and the continuation at 2560h. The active reader at 298Ah and its staging
record at 2A0Ah retain 128 bytes each. Layout checks verify the shell return
binding, CCP checksum, both B2 copies, common memory, MMS where present,
seven RSX admissions and the 62K and 63K TPA limits. No additional bank or
firmware change is required.

## Runtime evidence

All six packages passed the aggregate check. The startup gate read 64
boot transcripts and eight Chromium boots. The [summary](evidence/banked-1.5.2/runtime/qualification-summary.json)
identifies the tested revision and exact case counts. The
[log index](evidence/banked-1.5.2/runtime/log-index.json) maps original
and path-redacted hashes to the retained archive.

- The launcher built its runtime, booted the three factory profiles, preserved
  working disks and defaults, enforced session locking and created and wrote
  a disk. SDK examples assembled. The replacement reader transformed the
  test command and returned to the default reader.
- Both Standalone editions booted each selector without changing other slices.
  Both Slices editions installed offline in Chromium at positions 6 and 7
  for HD512 and HD1K. The installed disks passed high and low boots,
  CONFIG replay, PIP, filesystem and surrounding-byte checks.
- All 24 native cases passed across both geometries and editions, three host choices
  and fresh or upgrade destinations. The upgrade fixtures start with
  matching 1.5.1 package bytes and exercise protected files, overwritten
  program data, retained personal files and a destination reboot.
- The 73 input runs and eight queue cases include direct and associated
  execution, repeated edits, cancellation and warm returns. Observers
  checked 230 overlay and 230 neighboring jump snapshots. All 24 SHLL
  cases checked input and canary bytes, queued ECHO and return to A4.
  All 38 retained regression cases passed with the reruns described below.
- Chromium booted [eight local media files](evidence/banked-1.5.2/runtime/live-media.json)
  using compressed disks at 1350 px and the raw fallback at 390 px.
  The [guest transcripts](evidence/banked-1.5.2/runtime/live-browser.json)
  cover startup, INFO, VER, VER /V, TYPE BANKED.TXT and STAT MEM on
  cpmsim 63K MMS, plain 63K, 62K and RomWBW 63K. The Node runner passed
  all 42 Explore examples in each encoding. Both forms reconstruct the
  exact matching disk from the package.

### Reruns and limitations

Initial cpmsim fixture launches failed with an unavailable or unsuitable
host executable. The completed runs used the compatible cpmsim and dedicated
auxiliary fixture. Under concurrent load some RomWBW runs exhausted their
host waits during boot or association setup. The affected slice, Standalone,
shell, input and regression checks were repeated with the same guest
assertions. The harness allows longer host waits. The input reruns covered
the 62K overlay, repeated MMS input and TCAP warm return. Only completed
matching-image results count. The aggregate checker requires every case
exactly once and rechecks the retained image hashes.

## Controlled history comparison

The same 63K MMS test entered two commands and sent Ctrl-K, Ctrl-K, Ctrl-J
and Return. The [four logs](evidence/banked-1.5.2/history) record the same
outcome for both releases within each simulator build.

| RomWBW simulator SHA-256 | 1.5.1 | 1.5.2 |
| --- | --- | --- |
| `1401c578b09767b06a9791835c0d4da336de3ac308a691bffbfdc5560c8135c6` | priorTWO | priorTWO |
| `847abac8ffd1a2c0c5d1c7f436347591256c6f76d5d4e459eb940f5037a2a21e` | priorONE | priorONE |

Both used the same stock ROM. The first build is the package qualification runtime. The second failed
the history assertion, including on 1.5.1. This comparison does not isolate
the cause within the alternative environment or establish compatibility
with it. All five failed history runs (four profiles and the fallback test)
passed on the qualification build. No guest history code or expected response was changed.

## Reproduction

Use Python with assertions, z80asm, cpmtools and the existing private emulator
fixtures described in the [input guide](../../tools/association151/README.md)
and [package guide](../../tools/association151/packages/README.md). Use a
fresh workspace outside the checkout. Supply the published 1.5.1 ZIPs and
SHA256SUMS in `released`, the extracted old Slices kits in `previous-1.5.1`,
and the unchanged platform and package-lab inputs. Run the following in a
clean checkout at the source commit with absolute paths for Q and INPUT_KIT.

```sh
rev=1ecec959d5ec92bd44ffeb64607a83029c8b5fbd
export PYTHONDONTWRITEBYTECODE=1
bash tools/ccp15/build.sh "$INPUT_KIT" "$Q/fixed"
PYTHONPATH=tools python3 tools/association151/media.py "$Q/released"
PYTHONPATH=tools python3 tools/association151/layout.py "$Q/fixed/profiles" "$Q/fixed/composed" "$Q/released" > "$Q/layout.json"
cmp "$Q/layout.json" packaging/banked-1.5.2/qualified-images.json
python3 packaging/banked-1.5.2/pack.py "$Q/released" "$Q/fixed/composed" "$Q/package-lab/RCZ80_std.rom" "$Q/verified" "$rev"
bash tools/ccp15/build.sh "$INPUT_KIT" "$Q/replay"
python3 packaging/banked-1.5.2/pack.py "$Q/released" "$Q/replay/composed" "$Q/package-lab/RCZ80_std.rom" "$Q/replay-zips" "$rev"
diff -qr "$Q/verified" "$Q/replay-zips"
for zip in "$Q"/verified/*.zip; do unzip -q "$zip" -d "$Q/packages"; done
```

Return to the PR checkout. Set OLD_FIXED to the catalogued 1.5.1 build,
CP and RC to the emulator executables and CP_OBS and RC_OBS to the existing
input observers. RUNTIME and AUX point at the standard regression fixtures.
Use Node 22 or later and Python with Playwright and Chromium available.

```sh
export EXPECTED_VERSION=1.5.2 PYTHONPATH=tools PYTHONDONTWRITEBYTECODE=1
t=tools/association151/packages
rom="$Q/package-lab/RCZ80_std.rom"
python3 "$t/test_identity.py"
python3 "$t/compare.py" "$OLD_FIXED" "$Q/fixed" > "$Q/comparison.json"
cmp "$Q/comparison.json" docs/releases/evidence/banked-1.5.2/image-comparison.json
python3 tools/association151/campaign.py "$Q/fixed/composed" "$CP" "$RC" "$rom" "$CP_OBS" "$RC_OBS" "$Q/input-fixed"
python3 tools/association151/shell.py "$Q/fixed/composed" "$CP" "$RC" "$rom" "$Q/shell-validation" > "$Q/shell-validation.jsonl"
mkdir "$Q/regression-fixed"
ln -s "$Q/fixed/composed" "$Q/regression-fixed/composed"
ln -s "$Q/fixed/profiles" "$Q/regression-fixed/profiles"
python3 "$t/regress-resume.py" "$Q" "$RUNTIME" "$AUX"
for run in launcher launcher-extra browser slices standalone native; do python3 "$t/$run.py" "$Q" || exit 1; done
python3 "$t/live.py" "$Q" > "$Q/live.log"
python3 "$t/live_browser.py" "$Q"
python3 "$t/check.py" "$Q"
python3 "$t/collect.py" "$Q" "$Q/evidence"
```

The live runner derives the local preview from the 1.5.1 website in this PR.
It reads the actual factory and RomWBW disks from the ZIPs. Use the recorded
media digests to check a later website update. The public site still serves
the previous release. The preview retains the old download links and
console cache key. Update both and verify public cold boots separately
before treating the website as current. These tests do not cover physical hardware, sustained
timer performance or lossless unpaced serial input.
