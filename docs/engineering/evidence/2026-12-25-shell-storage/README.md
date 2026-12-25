# Three shell frames and a full command line in Bank 2

25 December 2026 · Isolated Banked 1.1 experiment

**Finding.** Three independent shell transients can save 36 bytes each and use a separate 125-character command line. The working arrangement costs two RSX admissions and 1,024 bytes of existing Bank 2 allocation. No extra application bank, common code, MMS service or TPA reduction was needed. The two services remain optional. A reference hold protects lifetime but cannot prevent a manager operation from overwriting a published command.

## Final runs

| Emulator | TPA | Maximum COM bytes checked | Three-level chains | Maximum COM runs | Busy overwrite |
|---|---:|---:|---:|---:|---|
| cpmsim | 63 KiB | 64,512 | 6 passed | 10 passed | Reproduced |
| cpmsim | 62 KiB | 63,488 | 6 passed | 10 passed | Reproduced |
| RomWBW RC2014 automatic | 63 KiB | 64,512 | 6 passed | 10 passed | Reproduced |
| RomWBW RC2014 forced | 62 KiB | 63,488 | 6 passed | 10 passed | Reproduced |

Each primary log has 20 successful frame comparisons and four rejected management actions. Each control log has two successful idle reloads and one reproduced busy overwrite. Primary and control observations are separate. The overwrite remains unresolved.

## What the guest does

The host starts MENU once. MENU publishes A0:FILES by byte. FILES publishes A0:VIEW by managed copy. VIEW publishes a 125-character line containing the maximum COM and a mixed-case ECHO after it. The CCP splits the line, launches BIG or MAX62, executes the remaining echo and reloads VIEW, FILES and MENU in that order. Each verifies every byte of its own frame before popping. The harness waits for the interactive cursor before typing again.

The first eight bytes of each frame are a padded executable basename. The next 28 bytes are distinct binary test data, including high-bit values. The CCP reads names from the top frame instead of selecting programs by depth. A0 and the R argument remain fixture conventions. The records do not implement the full proposed identity, ticket or schema checks. A fourth push must be rejected at depth three.

Two additional programs, BYTE and BULK, each publish a 125-character ECHO. A maximum-size program already pending on the original line runs **before** the shell command is retrieved. The entire 120-character payload must then reappear with original spelling, followed by correct state verification. This directly tests the lifetime of the full line as well as its transport.

## Memory ownership

| Item | Linked or occupied bytes | Existing allocation |
|---|---:|---:|
| XFRM large leaf | 201 code, 16 header reserved, 108 frame bytes | 768 bytes, including 512-byte carrier |
| XLIN compact leaf | 49 code, 1 count/status plus 125 text | 256 bytes, including 128-byte carrier |
| Bank 0 acquisition hook | 233 including both lookup blocks and prefix | 256 bytes vacated inside existing CCP |
| Common region or application banks added | 0 | 0 |

Four header bytes drive the current frame logic. The rest of the 16-byte header is reserved. Four workspace bytes remain outside the three frames and header. Two bytes remain on the command side. These are separate 128-byte workspaces. The compact leaf has three code bytes left. The hook has 23 bytes left in the region moved by [the previous experiment](https://github.com/CPMArchives/BetterCPM-Banked/pull/28). Its parser entry and resolver constants depend on the specific linked release. Do not assume that these bytes will fit a separate ECP extension or that the full ABI fits here.

The manager already provisions a directory and deferred copy area per ordinal. This experiment uses those mechanisms without reassigning their memory. The manager admits seven optional generations between cold boots. Two fresh admissions leave at most five other fresh ordinals. Removing a service does not replenish that budget. Three levels are demonstrated for this layout. Four full frames and the same header would require 160 frame bytes alone.

## Transfer comparison

A transient looks up the service with Function 182. For XFRM, a test client appends two nibbles per binary byte and commits only after 72 nibbles. For XLIN, a printable character travels in E with bit 7 set. The count remains unpublished until the commit flag is set. The ordinary append path rejects a 126th character and additional writes after commit. The alternate path uses the manager's F0h suboperations 7 and 8 to stage and deliver a 128-byte record to XLIN's own mutable storage. Both paths use the same bytewise CCP reader.

| cpmsim profile | Byte publication | Manager copy | Copy / byte |
|---|---:|---:|---:|
| 63 KiB | 262,408 T-states | 632,442 T-states | 2.41 |
| 62 KiB | 313,589 T-states | 634,183 T-states | 2.02 |

These are approximate incremental guest costs of writing 125 characters and checking count and final character, excluding lookup, CCP retrieval and shell reload. BENCH runs against the unmodified release CCP with the same two leaves installed. Each mode uses three paired 40- and 240-iteration sessions. Subtract the median control slope from each median transfer slope. The control clears the line and loops without writing. Simulated boot and keyboard polling introduce noise. See cost.txt for all 36 run totals. No timing claim extends to RomWBW or physical hardware.

The two manager calls do substantial registry verification and resealing in src/banked/rsx-leaf.mac. Counting gateway calls alone is misleading. Prefer the byte publication path for the next experiment. A future dedicated copy primitive would require its own comparison.

## Failure and control observations

- The original direct return bypassed the multiple-command splitter. Both cpmsim profiles printed a question mark for the combined line even though all three frames survived. The corrected hook jumps to the relocated MP07 worker entry at 248Dh after consuming a validated line. This bypasses history insertion for internal shell input.
- The guard fixture rejects an incomplete frame and an excess nibble. A second return request without acknowledgment clears depth. An uncommitted text fragment is discarded before keyboard input. EMPTY checks both logical counts. No memory erasure is claimed.
- The outer shell acquires a hold on each service using manager suboperation 3 and releases both using 4 at final pop. Unload and identical-image reload attempts during pending input must be refused, then the full chain must finish. Separate cold sessions verify identical reloads when idle. Final unload succeeds.
- **Busy-line weakness.** BUSY holds XLIN, publishes A, verifies that the normal append of B fails, stages a record containing B and verifies that A remains until delivery. Manager delivery then overwrites A with B despite the hold. The control is successful when it reproduces this weakness. These are trusted program interfaces. A production design must protect publication and prevent generic state replacement or isolate shell storage from that route. Abandonment must also release holds. The fixtures only pair holds on normal completion.
- Shell names and frames are still cooperative test inputs. No claim is made about arbitrary guest validation, authentication, malicious clients, operator escape, interrupted hold acquisition, remounted media or production readiness.

## Reproduction

Use the [1.1 fixtures and tools from the native study](https://github.com/CPMArchives/BetterCPM-Banked/tree/85147c69d8dbb9a1a555987d4618a7151d641c7b/docs/engineering/evidence/2026-12-25-native-shells). Set SHELL_LAB to their absolute root. This run used the local cpmsim 1.1-rc2 binary, RC2014 USB emulator with RomWBW 3.6.0 RCZ80_std.rom, Udo Munk z80asm 2.1 and cpmtools. Keep Python assertions enabled. Work in a new disposable directory containing this directory's sources and diskdefs.

Run python3 build.py to assemble the hooks and services and generate the test COM sources and binaries. Run python3 measure.py once for cpmsim timing. Check the binaries with shasum -a 256 -c SHA256SUMS. Use a separate copy of the built fixtures for controls, because each run creates a fresh platform directory.

```sh
for platform in cpmsim romwbw
do
    for size in 62 63
    do
        python3 run.py "$platform" "$size"
    done
done
```

Repeat with controls as a third argument in the other copy. The original primary runs predated BUSY.COM. Its presence is unnecessary for primary testing. Both suites used identical shared binaries. The main runner checks image hashes, extracted maximum COM size, TPA reports, event order and counts. Transcript redraws use separate lines with nonprinting bytes escaped and trailing whitespace removed.
