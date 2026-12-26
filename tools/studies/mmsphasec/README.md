# MMS Phase C · Isolated qualification

26 December 2026 · BetterCP/M Banked 1.1 · [Q10 contract](../../../specifications/MMS-Q10-INTERFACE.md)

**Disposition.** The original Phase B image failed. The corrected study candidate passed the two emulator campaigns and the additional staggered RomWBW campaign. Carry the corrections into Phase D integration. No production or ROM change, release approval or independent assessment is implied.

[Checked measurements and hashes](results.txt) · [Initial failure excerpts](failures.txt) · [Isolated corrections](correct.py) · [Automated checks](report.py)

## Results

| Measurement | cpmsim | RCZ80_std RomWBW |
|---|---:|---:|
| Fixed MMS charge | 512 bytes | 506 bytes including pre-save and scratch |
| Fixed headroom | 0 | 6 bytes |
| TPA through FCFFh | 64,512 bytes | 64,512 bytes |
| Pinned pool charge | 8,576 bytes | 8,576 bytes |
| Linked service tail | 1,237 bytes | 1,270 bytes |
| Initial free in simulated 8 MiB pool | 8,371,840 bytes | 8,371,840 bytes |
| Largest observed interruptible service depth | 30 of 48 | 30 of 48 |
| Interruptible validation | Masked | 6 of 22 |
| Standard input stream delivered in order | 96/96 | 96/96 |
| Staggered input stream delivered in order | — | 140/140 |

The 16-byte non-nested interrupt allowance leaves **two service bytes** on both machines and **zero validation bytes** on RomWBW. These are measured paths plus a budget, not an exhaustive stack bound. The monitor samples eligible instruction boundaries and excludes the RomWBW receiver's own return sequence. Changes to handler saves, compiler conventions, gateways or call depth require repeat measurement.

Across both RomWBW runs, 56 measured transitions from FD66h to the first enabled fetch took 205 T-states each. This interval excludes the EI delay and other portions of the request. The trace verifies the terminal frame at 6FFEh, continuation 4017h and arrival at 57ECh on 2,134 Function 190 entries per run. Standard and staggered peak delays from injection to receiver read were 418 and 506 T-states. cpmsim's timer-driven input path reached 71,757 T-states to the observed take marker. The mechanisms and endpoints differ. No maximum serial rate is inferred.

## Findings and corrections

1. The starting resident sources matched [Phase B](../mmsphaseb) by SHA-256. A 1,024-object owner scan reached 34 bytes of service stack depth. With interrupt allowance this needs 50 bytes. cpmsim also started eight bytes below the saved area's end. Use its full saved area. Save two temporary words in serialized writable operands during traversal. The banked code must remain non-reentrant.
2. The original RomWBW report received 12 of 16 bytes at 640 T-state spacing. The high application page had been displaced when the switcher inspected the selector. Start reception on Function 190 alone. Choose the longer interruptible path after decoding in the proper view. Interim measurements also caught the BUSY exit switching stacks too early and an eight-byte validation path. Preserve the BIOS stack through masking and inline the RESIZE parse.
3. The serial exhaustion test failed on both targets. The equal-size check used the address of the high size byte after overwriting the low difference. Preserve that difference in BC. The final test issues FFFFFFFFh once, rejects further allocation, checks zero MAXALLOC, retains the current size, frees and refuses another allocation.

## Campaign coverage

* **Entry and transfers.** The public example checks absence, installed success, a wrong key and rediscovery across two cold cycles. The Phase B guest runs all 15 services three times around RSX installation and removal. BIG checks all 63 KiB four times in each final run. [Blocks](blocks.mac) rejects both adjacent lengths for each primary packet and every unknown selector 14–255. It checks final-span boundaries, 16 SP placements, IX, IY, SP and interrupt state. [Limits](limits.mac) compares 257-byte patterns at five payload locations, including bank crossings, checks reserved bytes, empty endpoints, overlap and the last legal 192-byte block, then allocates the predicted maximum.
* **Ownership and mapping.** [Mapping](mapping.mac) saturates 32 grant associations, sums five INFO charges, refuses a low continuation and an insufficient MAP stack, checks both valid stack endpoints, DE, write-through, invalid release and retry. [Owners](owners.mac) fills 127 identities, compares row 127 and empty rows, exhausts 255 sender-local grant names and checks 1,024 objects, a 32-bit charge and cleanup. [Abandon](abandon.mac) enters the recovery gateway with SP=8 while mapped. The next guest verifies an empty report. [Serial](serial.mac) advances the disposable counter without waiting for billions of allocations.
* **Faults and timing.** The inherited wide guest exercises 32-bit counts and overlap with 27 switcher comparisons and 12 real BIOS stack probes. The old synthetic vector rewriter is skipped. The preservation guest checks packet guards, failures, partially completed data operations including backward copy, failed resize and a latched metadata error. Seven injected faults must fire per run. The obsolete invalid-owner-byte test is removed. The earlier spoof test remains. Ordered input is verified per marked operation, including owner reporting, alongside cpmsim timer stimuli. The extra RC run uses five arrivals per marked operation at staggered starting phases.

## Reproduction

Use the prepared [Phase B lab](../mmsphaseb) with its external emulator sources, baseline media, z80asm, environment variables, generated mmscompareirq runtime and mmsirqdirect build inputs. Run from tools/studies with fresh prefixes. The probes instrument emulators only. Each runner derives private guest sources and uses temporary media. The final report is required because the inherited ABI pass marker alone does not check every outcome.

```sh
bash mmsphasec/probe.sh
bash mmsphasec/run.sh pc11
TARGETS=rc SWPHASE=1 bash mmsphasec/run.sh pc12
python3 mmsphasec/report.py pc11cp pc11rc pc12rc
```

ORIGINAL=1 skips the corrections for diagnostic comparison. Expected failures must not be counted as qualification passes. Historical excerpts predate the expanded guest set. The original cpmsim depth reference was FD78h and the final probe uses FD80h. Compare resident hashes for build identity. Terminal timing or log hashes may differ on replay.

## Remaining boundaries

The launch and retirement driver simulates trusted OS calls. The 8 MiB backing pool and serial input are emulator fixtures. BUSY is forced, without executing an actual nested hardware handler. Shell integration, production termination hooks, actual mailbox users and devices, hardware timing, final SDKs and independent review remain outside this isolated result. Earlier stock-system discovery studies were not repeated here. No claim covers every RSX, hostile direct hardware access, NMI or all possible interrupt interleavings.
