# Dynamic CCP → Engineering Assurance | Banked 1.5.1

**Independent qualification requested for live reader retirement. Production merger and publication are on hold.** Report the verdict and any blocking findings to the Coordinator and Dynamic CCP.

Compare against [released 1.5](https://github.com/CPMArchives/BetterCPM-Banked/tree/banked-v1.5). The maintenance branch starts at 88992ba8, which includes the later 1.5 website update. [PR 139](https://github.com/CPMArchives/BetterCPM-Banked/pull/139) is the earlier experiment. Assess the production branch. No 1.6 decision or redesign is part of this change.

## Developer regression

[Collected matrix](evidence/2026-12-31-ccp151/matrix.json) · [Boot transcripts](evidence/2026-12-31-ccp151/boots.json) · [Package and media hashes](evidence/2026-12-31-ccp151/packages.json)

| Profile | cpmsim | RomWBW | MMS bytes, cpmsim / RomWBW |
|---|---|---|---|
| Plain 63K | Pass | Pass | Off |
| 62K fallback | Pass | Pass | Off |
| 63K MMS | Pass | Pass | 512 / 506 |
| 63K MMS with TCAP | Pass | Pass | 512 / 506 |

The eight developer profiles ran in isolated work directories with concurrent workers. The RomWBW command probes used the same private raw console emulator sources compiled with optimization. Driver probes used the platform lab. The independent rerun can use the serial recipe below. All 20 unstamped production images matched the corresponding isolated removal prototype. This does not substitute prior study tests for the developer runs.

Both base selector choices, both-copies-missing retry and five malformed history descriptor cases passed. Each full profile returned ? for six retired or unsupported inputs. On disposable 62K and 63K cpmsim disks with CCP.COM deliberately installed, both former switch commands reached that program and the prior variable survived warm return. Repeat with `PYTHONPATH=tools python3 -B tools/ccp15/resolution.py "$OUT/composed/base/cpmsim-63/drivers.img" "$PLATFORM_LAB/Banked-linear/cpmsim"` and the corresponding 62K disk.

## Scope and checks

1. Inspect the [linker](../../tools/ccp15/integrate.py). The direct built-in input call at 1EB0h remains. EXT retains the stack service at 4D00h and proceeds to normal CPX dispatch. Check for obsolete calls, selectors and stale workspace references. Verify that Bank 0 intervals 2493h–2565h and 288Ah–2AB2h are covered by B2STAT, including across maximum COM execution. These two spans add 211 and 553 bytes to 197, giving 961 bytes under test. The range table itself grows by eight bytes in separate slack. Remove the matching descriptors before reusing these spans. The Bank 2 loop shrinks by ten bytes to 232 on cpmsim and 244 on RomWBW. No change to the TPA or mandatory banks.
2. Prove retirement with a valid 1.5 MINI.CCP, a second valid name, an invalid reader and a missing name on disposable disks. Without other matching commands expect ? for the old selections and SHOW. Confirm ECHO, normal resolution, history, editing, variable and alias protection, save/load/merge, named directories, PATH, PROMPT and both stacks. Verify the earlier offline BCP1 path remains outside this change. No claim of new offline compatibility is made.
3. Check all eight profiles and both RomWBW base selector choices. Exercise 63K and 62K maximum and oversized programs, monitor protection, RCP startup, other packages, mutable state, exhaustion, unload/reload, exchange, failed and interrupted initialization, seven RSXs and safe eighth refusal. Include nested shells, ECP, associations, TCAP, device operation and MMS boundaries (512 bytes cpmsim, 506 RomWBW). Verify missing or damaged segment fallback, double failure and descriptor recovery.
4. Compare dispatch timing, private stack and interrupt opportunity observations with 1.5. Keep the existing 1.5 serial and timer limitations. The historical synthetic IM1 tests measure CPU entry only. No new sustained-service or physical-hardware claim.
5. Audit all six test kits. Review the [migration notice](../releases/BANKED-1.5.1.md), SDK, provider media, matching high and low segments and backup files, both slice geometries and 16-slice standalone images. No installed MINI.CCP or distributed live example. Check both VER forms on real package contents. The resident command previously returned the old banner on a trial build stamped only in VER.COM and BANKED.TXT. Inspect RCP.CPX code and carrier checksums and ensure its only payload change is the label. Verify 1.5 scripts and third-party compatibility implications are disclosed.

## Reproduction

Use the existing 1.5 kit and emulator labs, including the raw Ctrl-J console build. Use disposable emulated storage only. Keep MD0 clear of user data. Set KIT, PLATFORM_LAB, RAW_KEY_LAB, TEMPLATES, OUT and PACKAGES to absolute paths, with fresh output directories. TEMPLATES holds the six original 1.4.1 archives and their pinned SHA256SUMS. REV is the full source commit for package provenance. Use the product revision cited by the evidence when comparing archive hashes.

~~~sh
unset BCPM_TRANSFER BCPM_CCP15_FAST
bash tools/ccp15/build.sh "$KIT" "$OUT"
bash tools/ccp15/verify.sh "$OUT" "$PLATFORM_LAB" "$RAW_KEY_LAB"
python3 -B tools/ccp15/evidence.py "$OUT" > "$OUT/matrix.json"
p=packaging/banked-1.5.1
python3 -B "$p/pack.py" "$TEMPLATES" "$OUT/composed" "$RAW_KEY_LAB/RC2014/RCZ80_std.rom" "$PACKAGES" "$REV"
python3 -B "$p/verify.py" "$PACKAGES" "$OUT/composed" "$REV"
for k in 62 63 mms; do
  python3 -B "$p/boot.py" "$PACKAGES/BetterCPM-Banked-1.5.1-cpmsim.zip" "$PLATFORM_LAB" "$k"
done
for kit in Standalone Standalone-MMS; do
  for k in 62 63; do
    python3 -B "$p/boot.py" "$PACKAGES/BetterCPM-Banked-1.5.1-$kit.zip" "$RAW_KEY_LAB" "$k"
  done
done
~~~

The [input manifest](evidence/2026-12-31-ccp151/images.json) covers 20 composed developer images before release stamping. Those images intentionally inherit 1.4.1 labels. Use only complete matched builds. Never mix files with installed 1.5 disks. Preserve the existing 1.5 archives and website until separately authorized.

## Developer observations

The product source for the development packages is [36d9f77215143f0037873e43180f3ce4aa87c036](https://github.com/CPMArchives/BetterCPM-Banked/tree/36d9f77215143f0037873e43180f3ce4aa87c036). Use that SHA as REV for archive comparison. The follow-up evidence and timing helper are on the same PR. The two unnumbered candidates cover [retirement](decisions/pending/2026-12-31-ccp151-remove-reader.md) and [version reporting](decisions/pending/2026-12-31-ccp151-resident-version.md). Consolidate the first with the earlier PR 139 proposal once, preserving the difference between the study and implementation.

The [archive audit](evidence/2026-12-31-ccp151/packages.json) checked outer and inner SHA-256 manifests, all 20 stamped images, media provenance, resident CPX integrity, factory mappings, paired system and backup files and the absence of MINI.CCP. The [seven boot transcripts](evidence/2026-12-31-ccp151/boots.json) cover the three cpmsim factories and both high and fallback paths on ordinary and MMS standalone kits. The tested disks were byte-identical to the revision-pinned packages. Only source references and dependent manifests changed on repacking. Slice checks examined the two disk formats for both editions. They do not constitute an installation on physical media.

### Timing and stack review

Use ordinary base/romwbw-63/drivers.img from each unstamped build. Old refers to the 1.5 control and new to the 1.5.1 candidate. Build the gap observer in a private prepared emulator tree using tools/ccp15/timing/instrument.sh. The probe measures the complete interrupt gap overlapping a dispatch, including the adjacent eligible boundaries. Dispatch time alone excludes line acquisition.

~~~sh
export PYTHONPATH=tools
for label in old new; do
  disk="$CONTROL"
  if [ "$label" = new ]; then disk="$OUT/composed/base/romwbw-63/drivers.img"; fi
  python3 -B tools/ccp15/timing/extended.py "$GAP" "$ROM" "$disk" > "$OUT/$label.gap"
  python3 -B tools/ccp15/timing/reader.py extra "$GAP" "$ROM" "$disk" > "$OUT/$label.extra"
done
python3 -B tools/ccp15/timing/reader.py "$OUT"
python3 -B tools/ccp15/observe.py "$RUNTIME" "$OUT/composed" "$CONTROL_CPMSIM" > "$OUT/cpmsim.json"
~~~

Use the cpmsim kit's runtime directory for RUNTIME and the matching 1.5 base/cpmsim-63/drivers.img for CONTROL_CPMSIM. The [cpmsim probes](evidence/2026-12-31-ccp151/cpmsim.json) exercised six paths. Peak observed loop and editor stack use was 24 and 14 bytes. The gate observer recorded no eligible interrupt boundary inside the observed Bank 2 or bridge regions. These are sampled paths, not worst-case proofs.

The 17 [old](evidence/2026-12-31-ccp151/old.gap) and [new](evidence/2026-12-31-ccp151/new.gap) matched samples returned identical first response lines and dispatch costs. Every overlapping gap fell by 37 T-states. This is negligible. In the [additional control](evidence/2026-12-31-ccp151/old.extra) and [candidate](evidence/2026-12-31-ccp151/new.extra) samples, the first DIR /VER had a much larger gap of 1,127,156 T-states on **both** builds. The second invocation measured 33,759 and 33,722 respectively. Both DIR dispatches used four fewer crossings and 324 fewer T-states on the candidate. The first-use interval merits separate observation. These paired samples establish neither its underlying cause nor a general bound.
