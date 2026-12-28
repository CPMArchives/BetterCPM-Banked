# Does state follow a CPX when the profile moves?

28 December 2026 · experimental builds only · follow-up to [Banked #112](https://github.com/CPMArchives/BetterCPM-Banked/pull/112)

Yes, for one counter per entry. The earlier study found only three spare bytes in the original Banked control area. Rewriting the control routine reduced it from 219 to 215 bytes in a 222-byte region. Four of the seven remaining bytes now hold test values. Only three remain free, even though the unmodified build report still counts seven. Production would need a checked reservation.

## Observations

| Guest | Modes in results.json | Largest COM exercised | MMS resident code with MMS enabled |
|---|---|---:|---:|
| Standard cpmsim | flat | 57,344 bytes | n/a |
| Standard RomWBW | rom | 57,344 bytes | n/a |
| Banked cpmsim | cp plain, cm active, cl fallback | 64,512 / 64,512 / 63,488 bytes | 512 bytes |
| Banked RomWBW | rp plain, rm active, rl fallback | 64,512 / 64,512 / 63,488 bytes | 506 bytes in 512 |

The active RomWBW trial initializes MMS on disposable media. The fallback trials check 62K execution without asserting active MMS. Standard uses its own 56K layout. The Standard COM checks its last byte at E0FFh before printing LOADED. The 63K Banked probe verifies through FCFFh. All trials use emulators.

1. With RCP present, fill the profile with Q, U and V. Obtain Q1 Q2 U1 V1 V2 V3.
2. Attempt a fifth package W. Observe one profile error. Load Q again and request removal of absent W. Q3 U2 V4 confirm continuity across the sequence.
3. Remove U from the middle. V5 follows its entry. U restarts at U1 when reloaded. Remove the last entry U and first entry RCP. Q4 and V6 survive both moves.
4. Restore RCP, list entries and run the large COM. Q5 and V7 survive. Unload and reload Q. Q1 and V8 distinguish a fresh instance from its unaffected neighbour.

[Observed markers and source disk hashes](results.json) cover the images before temporary fixture insertion. Both RomWBW MMS-kit runs use the same media with different boot selections.

## Scope

The fixtures use distinct first letters to find entries in a single page. They access 4FDAh–4FDDh on Banked and CPTABLE+32 on Standard (E28Bh cpmsim, E286h RomWBW). These addresses depend on the exact builds. The Standard experiment uses four of seven trailing bytes. No public interface or implementation rights over those bytes are implied.

The profile can manage lifetime for tiny values. A name alone cannot detect a different binary installed under the same name. The experiment cannot establish safe replacement, session isolation, interrupted updates or a useful general storage size. Retain the removal behavior as a regression test. Before adopting any layout, test explicit identity and version checks with two different packages sharing a stem, and verify session destruction. Keep runtime pointers outside preserved state.

## Reproduction

Use fresh disposable source exports. Copy this directory's scripts and profile.inc into the scratch root. Set BANK and STD to the two local repositories. Set INPUTS to the Banked builder kit containing source and disks, STD_IMAGES to the Standard 1.4.1 cpmsim kit images directory, STD_SIM to the Standard cpmsim executable and LAB to the emulator directory with Banked-linear, RomWBW and RC2014 as used in trial.py. Use absolute paths, the normal project build dependencies including z80asm and cpmtools, and pyte for Standard acceptance.

```sh
set -e
git -C "$BANK" archive 6aebccdbff82759a68ac6fe455a910ff11349d4c | tar xf -
mkdir standard
git -C "$STD" archive 81fcc62d9cb38b133567e9ddc9a74ac65e816b8c src tools metadata third_party | tar xf - -C standard
echo '{"source":{"revision":"81fcc62d9cb38b133567e9ddc9a74ac65e816b8c"}}' > standard/build-state.json
python3 inject.py
bash build.sh bank
bash build.sh rom
bash build.sh flat
bash test.sh
```

The injection edits both exported config.mac files. Never apply it to a working checkout. The trial script copies each disk before adding probes. verify.py checks the ordered markers and generates observed.json. Compare the markers independently of disk timestamps and toolchain differences.

The eight guest trials repeated with identical marker and disk records. The separate Standard cpmsim checked distribution run passed after making pyte available. Its distribution disk compared byte for byte equal to the one used here.
