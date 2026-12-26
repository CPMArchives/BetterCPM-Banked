# Native nested shells on BetterCP/M Banked 1.1

25 December 2026 · Isolated emulator study · Production integration pending owner review

The default CCP can select a shell after ordinary queued input, run a COM occupying the entire advertised TPA, then reload the child and parent in order. Neither shell writes a batch record. No extra bank, common bytes or reduction of TPA was needed.

| Guest | Selected TPA | Maximum COM verified | Complete chains | Result |
|---|---:|---|---:|---|
| cpmsim | 63 KiB | BIG, 64,512 bytes | 7 | Pass |
| cpmsim | 62 KiB | BIG, 63,488 bytes | 7 | Pass |
| RC2014 RomWBW auto | 63 KiB | BIG, 64,512 bytes | 7 | Pass |
| RC2014 RomWBW forced | 62 KiB | MAX62, 63,488 bytes | 7 | Pass |

Each row is one final fresh boot session. The harness extracts and checks the exact COM length before boot, then checks VER /V, guest edge markers and ordered shell output. The 63 KiB extent is 0100h–FCFFh and the 62 KiB extent is 0100h–F8FFh. Each guest ran nine maximum programs including two outside the chain. Each full chain starts with a single host line. The host waits until the interactive cursor returns. The child and parent each verify all 16 pattern bytes before popping. Ordinary warm returns include JP 0. MENU and FILES are deterministic transients.

## What ran

- Before service installation, exercise mixed-case VAR, multi-command processing, a standalone SUBMIT and the maximum COM. Repeat the maximum COM after unloading.
- Run MENU twice. Run MENU with VER /V pending. Start MENU inside JOIN.SUB with a trailing batch echo. Combine both queues with SUBMIT JOIN;VER /V. The observed order is MENU push, batch echo, pending VER, FILES push, maximum COM, FILES resume, MENU resume, editor.
- Start A0:MENU from A1 with A1 decoys for both shell names. The qualified chain ran at A1 and returned there. No decoy ran. This tests a fixed drive/user/name, not media changes, content authentication or replacement at the same pathname.
- ERROR launches a nonexistent ordinary command. One question mark appears, then MENU resumes. LOST requests a nonexistent continuation. One question mark appears and the next acquisition clears the unacknowledged stack and goes to the editor. GUARD proves zero depth, four pushes, overflow, wrong-tag verification and pop rejection, ordered unwind and underflow. Four guard passes per session. Only two real shell levels were exercised.
- DROP requests removal while a frame exists. Removal succeeds and the editor returns. Reload yields empty state and a working chain. RESET dispatches COLD with a frame active. The startup banner reappears, the selected TPA persists, and a fresh service passes GUARD. No active-unload lock was implemented.
- Transcripts preserve editor redraws on separate lines, escape control bytes and trim trailing spaces. Earlier queue-based fixtures from commit 47e1e907 also passed all four baseline reruns. The final harness uses SUBMIT only in the explicit batch tests.

## Implementation and costs

The release CCP calls its multiple-command worker after checking SUBMIT. A three-byte JP replaces CALL CCP_HINIT at 1F6Ch. With no valid action the hook executes that displaced call and rejoins at 1F6Fh. Otherwise it publishes counted command text to the ordinary dispatch path. It does not replace the loader or the interactive prompt renderer.

| Resource | Measured use |
|---|---|
| Bank 0 hook | 81 bytes instructions, 20-byte resolver request, 92 bytes counted test strings, 193 total |
| CCP slot | 8,704 bytes unchanged, including CRC. Hook occupies 3CF6h–3DB6h, leaving 63 bytes in the vacated region |
| Bank 0 scratch | 256 bytes at 1D00h–1DFFh reassigned to the paired command buffers, including their header. The fixed 256-byte variable edit area starts at 1C00h |
| Bank 2 XNSH | 174 code bytes, 66 mutable bytes (depth, four 16-byte frames, action), 512-byte BRSX carrier, one 768-byte allocation and one admission ordinal |
| Additional common or application memory | 0 bytes |

The linked count/text/original addresses were 3CF7h, 3CF8h and 3D77h. The binary experiment redirects 93 reviewed operands plus the PW_BIND relative pointer, retaining count at RAW minus 128. Startup scratch is reused only after acquisition. The 455-byte MCL runtime begins at 3DF6h and variable state at 3FBDh. Treating zero padding as free would overwrite live state. This placement depends on the 1.1 editor and variable sizes. A source implementation must assert ownership and independently qualify startup, editing, variable import and every supported build.

The optional leaf uses the normal Function 182 service interface for transients. Operation 5 consumes an action, 6 arms one. A zero action at nonzero depth requests a return, mapped by depth to one of two names. An in-flight return marks the latch FFh before dispatch. A failed return cannot loop. This closed fixture assumes cooperative clients and the two known identities. It does not define a general ABI, validate arbitrary resume tokens, or protect against malicious programs.

## Failures and design implications

The first hook tried the public lookup convention inside the CCP. Both 63K guests stopped after service load with !]. The private LOCALLOOK path in src/banked/console.mac accepts only S0 (NDR). The working study resolves XNSH through Bank 0 RR_ENTRY, checks for an exact S1–S7 offset using the linked stride, then calls ROUTEX operation 4. The prototype reads address constants from the linked system and is tied to these verified images. A production build should expose a checked internal operation with symbolic links and load lifetime rules. Do not ship this patcher.

The first RomWBW 62K attempt entered recovery with CCP failed. The combined medium shares the CCP prefix but remaps its last 1,408 bytes from sector 135 to sector 239. Updating only the primary copy left the fallback CRC stale. The final builder reconstructs and checks both copies independently using the mapping in tools/build_banked_tpa.py. Both profiles boot from the same patched system sectors. The FILES fixture chooses MAX62 on the forced fallback.

The alternative disk queue already works for simple demonstrations but couples continuation to batch cancellation. A permanent core stack would avoid dynamic removal and admission costs at the price of fixed storage. The optional service demonstrated here keeps the existing footprint when absent but adds a resolver lookup on editor entry. Latency was not benchmarked.

## Recommendation for review

Retain the tested selection order and one-shot recovery. Next specify a versioned, bounded interface for registered identities, state ownership, explicit return, cancellation and emergency unwind. Decide whether to refuse active unload or require explicit cancellation. Replace depth-derived names and instruction-address dependencies before integration. Keep MMS caching, suspended tasks and interactive applications separate. No physical hardware, exhaustive editor regression, fault injection into arbitrary frames, security isolation or production release qualification is claimed.

## Reproduction

Use a clean work directory with copies of the MAC sources, build.sh, patch.py, run.py and diskdefs. Set SHELL_LAB to an absolute fixture root containing repo at 9d3dea7fee4802bfd3d4ce8ceeb56b223d4b5eb6, unpacked BetterCPM-Banked-1.1-cpmsim and BetterCPM-Banked-1.1-Standalone kits, RomWBW 3.6.0 RCZ80_std.rom and bin/cpmsim and bin/rc2014-usb. Provide Udo Munk z80asm 2.1 and cpmtools on PATH. This run used the local 1.1-rc2 cpmsim executable and RC2014 USB emulator. The ROM SHA-256 was d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb. The runner checks factory image hashes and operates on fresh copies. Use Python with assertions enabled.

```sh
sh build.sh
shasum -a 256 -c SHA256SUMS
python3 run.py cpmsim 63
python3 run.py cpmsim 62
python3 run.py romwbw 63
python3 run.py romwbw 62
```
