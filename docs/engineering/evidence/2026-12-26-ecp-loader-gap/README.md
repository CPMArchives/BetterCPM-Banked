# Native ECP feasibility on BetterCP/M Banked 1.1

26 December 2026 · Isolated experiments on cpmsim linear and RC2014 with stock RomWBW. [Measured output](results.txt) · [Decision for review](../../decisions/pending/2026-12-26-ecp-loader-gap.md)

## What fits

The unmodified release linker accepted each placement with its normal overlap checks. Control and experimental builds used the same inputs. The recorded memory maps and the bytes of the linked common component match between each pair. The 63K RC2014 switcher has a separate layout from cpmsim. A component length in the disk map does not measure resident common occupancy.

| Private allocation | Inclusive addresses | Bytes |
|---|---|---:|
| Existing loader FCB | 496D–4990 | 36 |
| Core including two state bytes | 4991–4A3C | 172 |
| Unused between routines | 4A3D–4A5F | 35 |
| Validated response | 4A60–4ACA | 107 |
| Unused before DMA | 4ACB–4AFF | 53 |
| Existing record buffer | 4B00–4B7F | 128 |

The private public-BDOS dispatcher grew from 157 to 162 bytes. CCP payload grew from 8694 to 8695 with seven spare bytes after CRC. Total incremental linked payload is 285 bytes. The core includes the enable and continuation bytes. The input comes from the existing original-spelling buffer and accepted replies reuse the existing command buffer. The tail terminator is suppressed at 0100h.

The loader FCB and DMA addresses come from tools/build_banked.py. CCP_LEOF copies 36 bytes, launch.mac copies 128 bytes per record and the warm path in console.mac clears page zero. Neither new block occupies the CCP reload area, callback stack, 0800h mapper, FDF or XSUB slots, drive query, RSX stream, recovery or slice entry code. The earlier file workspace relocation into 4A00h would collide. No combined MMS, native shell, alternate CCP or file-workspace build was attempted. This gap requires explicit exclusive ownership before integration.

## What the guests exercise

The private trial uses selector 238 and one fixed A0:ECP.COM. ON and OFF change the idle flag. A true unqualified miss after ordinary search invokes the resolver with the effective line, without a prefix. A zero result declines, FFh handles, and lengths 1 through 127 supply printable ASCII. GET checks all 128 bytes before validation. A reply is accepted only while pending. The warm CCP consumes the result before its next input. One replacement dispatch suppresses further ECP lookup. No reply follows normal failure cancellation. The demonstration resolver selects fixtures by first letter. It is unsuitable as a general command parser.

The main run includes disabled and cold defaults, normal precedence, bypass and qualified forms, malformed names, oversized and empty programs, a deliberately inconsistent first extent producing READ ERROR, and an unavailable P drive. It checks missing and empty resolver files, decline, no reply, malformed length, embedded NUL, a wrapping packet address, handled, and an unresolved rewrite. A resolver changes DMA and user before requesting DMA.COM. The target verifies A0 and reads a marker to 0080h without setting DMA. An A1 decoy checks fixed A0 resolution and return to A1. Both a 127-byte input and 127-byte replacement retain the last character.

Real SUBMIT and semicolon queues exercise ordering and cancellation. The resolver never writes the queue. Each main run checks the size of BIG.COM and executes it through ECP three times, including from A1. The history run recalls the mixed-case original with Ctrl-K and tests variable expansion. RomWBW uses one slice for unavailable P and sixteen for an available empty P. The first sixteen-slice attempt exposed the incorrect assumption that P was unavailable. A concurrent RomWBW repeat reached startup INFO but exceeded the 15-second prompt limit on cold restart. The harness allows 60 seconds for COLD and 30 for individual markers.

## Reproduction and limits

Run bash docs/engineering/evidence/2026-12-26-ecp-loader-gap/reproduce.sh from a complete checkout with Python 3, Git, Udo Munk z80asm 2.1 and cpmtools. Set ECP_PLATFORM to a fixture root containing Banked-linear/cpmsim, RC2014/rc2014-usb and RC2014/RCZ80_std.rom. All guest writes go to fresh copies. The wrapper assembles the steps used in the lab. Results retain raw transcript hashes and final console lines with editor redraws removed. Disk hashes precede guest fixture insertion.

| Fixture | SHA-256 |
|---|---|
| cpmsim | cf9879071f95837cc450dd8f6f46b3be5e784f9ac36ca3ea5afba6b367129f02 |
| rc2014-usb | 847abac8ffd1a2c0c5d1c7f436347591256c6f76d5d4e459eb940f5037a2a21e |
| RCZ80_std.rom | d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb |
| z80asm | edc437faf8b685efe0d408aa18830d844eaf9393f6f1f030187ef720f75433fc |

The invalid live PATH count guard was inspected only. No injected physical media faults, hardware tests, independently verified stack bounds or named resolver chains. Source ordering is observable but the trial exports no source tag. Printable text validation does not restrict command meaning. Privilege, cancellation during resolver execution, alias or queue expansion across repeated dispatches, and ownership of the private interval need separate review.
