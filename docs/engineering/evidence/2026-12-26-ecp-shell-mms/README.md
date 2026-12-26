# Hybrid command accounting with active MMS and XONE

[Results](results.txt) · [Conditional acceptance](../../decisions/pending/2026-12-26-ecp-accounting-conditional.md) · [Placement trial](../../decisions/pending/2026-12-26-ecp-split-hook.md) · [Waiting shell context](../../decisions/pending/2026-12-26-ecp-parked-shell.md)

The question is whether a maximum COM and a real MMS allocation can run during a resolver-generated command with three or four live shell frames. The comparison uses the [Phase F hybrid build](https://github.com/CPMArchives/BetterCPM-Banked/tree/36445d6ff53410e2402068a1e1d1e737f53d092a/docs/engineering/evidence/2026-12-26-ecp-hybrid) based on Banked 4dec2c0a. All images are disposable. No firmware or physical media changed.

## Results

All four corrected profiles passed. The 20 maximum COM executions include 16 at full shell depth. The guest checked 56 frame restorations and the host decoded 24 public MMS reports. A separate clean cpmsim run reproduced both corrected transcripts and overlay hashes. The same system image supports either depth on each platform. Only the shell service and its clients change.

| Emulator | Levels | Fixed MMS bytes | TPA bytes | MMS free before and after | Verified pops |
|---|---:|---:|---:|---:|---:|
| cpmsim | 3 | 512 | 64,512 | 122,240 | 12 |
| cpmsim | 4 | 512 | 64,512 | 122,240 | 16 |
| RC2014 RomWBW | 3 | 506 | 64,512 | 244,992 | 12 |
| RC2014 RomWBW | 4 | 506 | 64,512 | 244,992 | 16 |

## What the guest checks

Both configurations use one large XONE allocation. MENU, FILES and VIEW are the baseline. The stress case adds TOOLS. The three-level variant changes the service ceiling and checks refusal of a fourth frame. The four-level variant checks refusal of a fifth. At the limit the caller also verifies rejection of generic copy while the 125-character generated line is live.

The deepest shell requests RUNMAX, FPROBE, PING and a final echo on one line. The resolver replaces RUNMAX with the maximum 64,512-byte COM. The guest fills and verifies the TPA through FCFFh and returns through BDOS and BIOS. FPROBE independently requests 102,401 bytes, accounts for 102,528 bytes of payload and a 256-byte reservation, then releases them. These two transients run sequentially with all frames still live. Each resumed shell reads the remaining allowance and verifies all 36 bytes of its own saved frame before popping it.

| Entry | At RUNMAX | At generated PING | Units reported on each pop |
|---|---|---|---:|
| JNEST | 82 | 81 | 1 |
| SUBMIT NEST | 91 | 90 | 0 |
| SUBMIT SPENT | 90 | Refused before resolver entry | 0 |
| JNEST with two intervening typed ECHOs | 82 | 81 | 1 |

The two hex digits encode source, inherited script level and remaining allowance after admission. A high digit of 8 identifies the shell at level zero and 9 the shell at level one. Four units and two script levels are deliberately small test settings. The denial case must report the exhausted allowance, discard generated text, unwind every shell and leave the service usable. After the four chains, EMPTY checks zero depth and line length. XONE must unload. The previous hybrid suite then exercises ordinary pending commands, both kinds of script producer, equal-count ambiguity, cancellation, a 127-byte rewrite and a maximum COM outside the shell. The public MMS probe brackets the entire run as well as running at each maximum depth.

## Why the saved context matters

The control preserves origin for generated pending text but resets the allowance when an unrelated typed command runs. JNEST consumes one unit and publishes its shell command. The typed ECHO runs first according to the [existing command selection proposal](../2026-12-25-shell-contract/README.md). The next resolver prints 83 instead of 82. The shell ends with two units instead of one. The same control clears the submitted level too early.

The corrected hook saves the remaining allowance and level on the first typed interruption of a published request. Further typed siblings get their own allowances. At shell selection it restores the saved pair and clears the obsolete queue expectation. A single origin byte distinguishes ordinary acquisition, a shell-generated remainder and a waiting shell. The editor clears the origin. A negative resolver return does not grant fresh units.

## Experimental placement

The patch verifies the original command package and changes its existing Bank 0 input destination. The command package, startup verification code, common component, early MMS entry and fixed MMS slot remain byte-identical. The manager overlay is the earlier XONE experiment. The installer updates the core and recovery checksums and checks pre-existing bytes before writing each region. All addresses below are private to the measured profiles.

| Bank 0 start | Installed bytes | Function |
|---|---:|---|
| 0500h | 64 | XONE lookup, read operation, editor return |
| 0580h | 125 | Input selection and shell return |
| 07C2h | 49 | Save a waiting context |
| 07F3h | 11 | Preserve script level for shell work |
| 16E2h | 20 | Restore the saved pair |
| 4EC1h | 61 | Entry jump, line copy and lookup packet, replacing 16 bytes |

An initial depth check at 12E1h passed on cpmsim. Both RomWBW configurations returned to the prompt without the JNEST resolver marker. The [RC installer](../../../../src/banked/mms/rc/install.mac) copies its warm routine to 12D8h during activation, covering 12E1h. The final check at 07F3h keeps the entire 12D8h–12FFh region unchanged. The verifier also compares the service patch area, prompt storage and staging space with the parent.

The six regions total 330 bytes including the replacement. Three additional state bytes occupy 48FCh–48FEh. The changes to the manager and script synchronization replace existing instructions. No common or TPA bytes are added. The two depth settings use the same storage allocation. Empty ranges in one configuration do not imply availability in another. For example, a different FDF configuration uses 0580h. A production linker must own and check these ranges.

## Limits and reproduction

This isolates accounting and memory coexistence using the earlier single-allocation XONE implementation. It does not incorporate the separate [session-specific manager and callback study](https://github.com/CPMArchives/BetterCPM-Banked/tree/4bad2c3ae59b0eaf64ad63e6c66f452da139e9dd/docs/engineering/evidence/2026-12-26-shell-session). That study instead moves the cold guard. Its manager and admission protocol, interrupted handoffs, independent hold ownership, multiple outstanding requests, hardware, task switching and a dual-layout release are outside these results. A legacy producer replacing a queue with exactly the expected count remains ambiguous.

Pass the completed base directory from the linked hybrid study to bash run.sh with ECP_PLATFORM set as in that study. The wrapper creates a new lab, assembles controls and corrected variants, runs both depths and writes results.txt there. Optional trailing arguments select cpmsim or romwbw. The original campaign ran the controls and corrected variants concurrently. The verifier decodes the guest transcripts after removing terminal redraws and reconstructs each overlay to compare the protected regions against the source builds.
