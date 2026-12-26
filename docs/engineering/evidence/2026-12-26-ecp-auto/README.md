# Automatic handoff recovery with hybrid accounting

[Guest results](results.txt) · [Candidate decision](../../decisions/pending/2026-12-26-ecp-native-handoff.md)

This is an isolated integration of the [native shell candidate](https://github.com/CPMArchives/BetterCPM-Banked/tree/8b4463d1b1d41dc1d6e8bfa0e408fb551917376a) and the [hybrid ECP study](https://github.com/CPMArchives/BetterCPM-Banked/tree/36445d6ff53410e2402068a1e1d1e737f53d092a/docs/engineering/evidence/2026-12-26-ecp-hybrid). The [PR #65 experiment](../2026-12-26-ecp-session/README.md) exercised the earlier PR #58 reservation with explicit close. The native manager instead checks live depth. The loader and CCP detect unfinished transfers. This avoids reclaiming valid shells on every warm boot.

## Verified emulator results

| Platform | Depth | State bytes per client | Fixed MMS bytes | TPA bytes | Free MMS bytes before and after | Result |
|---|---:|---:|---:|---:|---:|---|
| cpmsim | 3 | 26 | 512 | 64,512 | 122,240 | Pass |
| cpmsim | 4 | 17 | 512 | 64,512 | 122,240 | Pass |
| RC2014 RomWBW | 3 | 26 | 506 | 64,512 | 244,992 | Pass |
| RC2014 RomWBW | 4 | 17 | 506 | 64,512 | 244,992 | Pass |

Across four boots the verifier confirmed 20 automatic cancellations, four successful pause and wake cycles, 42 nested frame returns across twelve complete chains, 16 maximum COM runs and 20 decoded MMS reports. Both platforms retained the original common, fixed MMS and early entry bytes. The results qualify the tested handoff paths under emulation. They do not establish general recovery after media failure.

## Interruption tests

The first five tests each require one automatic cancellation. No cleanup command runs between them. Successful removal and reinstallation follow the fifth.

| Guest action | Expected observation |
|---|---|
| LOST rejects malformed commands and a stale SDK token, then returns via JP 0 | CCP cancels the unfinished registration |
| PARTIAL exits after writing one state nibble | No partial state reaches a child |
| NOACK publishes ECHO ONCE and exits on reload before claiming | One echo, one cancellation, no retry |
| LOST followed by queued PING | Loader cancels before the queued transient, which reports 43 |
| ESCAPE receives Ctrl-C at BDOS line input | The editor never returns to the transient and the shell cancels |
| PAUSE, attempted removal, WAKE | Removal refused and the saved state restored |

Each depth then runs three complete chains. JNEST invokes a shell through the resolver. The second run interposes two typed ECHOs. Both runs must reach RUNMAX at 82 and PING at 81. The third deliberately clears a published request with SHCLEAR before SUBMIT SPENT. The replacement spends its last unit on RUNMAX at 90. The generated PING and trailing echo must be suppressed. This explicit cancellation is a separate regression test. Each return checks all client state. In the transcript the two digits after Pop give depth followed by remaining units.

The deepest frame publishes 125 printable bytes. The guest runs a 64,512-byte COM through FCFFh, then the public Phase F allocation probe, while all frames are live. Another maximum COM runs after unloading. The driver decodes five MMS reports per boot and checks STAT MEM before and after.

## Placement and compatibility

The old identity routine at 11B5h would overlap the native reader at 11B8h. The combined build places the comparison in the existing four-record overlay, using 504 of 510 payload bytes plus two CRC bytes. The reader occupies 72 bytes and the manager fills its 2,048-byte slot. The key holds the activation sequence and admission page. It is checked when parking and selecting a line. Pending text from a published line keeps shell origin. An ordinary typed sibling receives its own allowance. The overlay must be read for pending input as well as editor selection and COM launch. The tests assume readable system media.

The three-level profile uses the unchanged native service and SDK. The four-level experiment changes the service and matching test clients to use four 27-byte frames instead of three 36-byte frames. Each retains the ten-byte resolved executable identity. This leaves 17 application bytes instead of 26. Both use the same 108-byte frame area and one 768-byte allocation. The four-level kit is incompatible with ordinary three-level SDK binaries. Retain three levels as the deployment baseline. No shipping image or standard SDK was changed.

## Reproduction

Use the completed base directory and ECP_PLATFORM from the hybrid study. Supply the native candidate checkout at the linked revision. Run `bash run.sh "$base" "$native"` here with Python assertions enabled. The script creates a fresh directory and prints its path. Each depth uses independent disposable images. The validator compares the common component, fixed MMS slot and early entry to the hybrid baseline and verifies the overlay CRC and transcript ordering.

The first host expectation for the queued PING incorrectly used 03. The existing pending-command convention gives 43. The pause fixture was also moved after its state initialization before qualification. Fresh builds reproduced the disk images and guest binaries byte for byte, and repeated cpmsim output matched after removing terminal redraws. The study excludes mid-instruction faults, unreadable overlay media, concurrent owners, physical hardware and release qualification.
