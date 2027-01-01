# Banked 1.6 Phase B — kernel CRC and loader service windows

31 December 2026 · Dynamic CCP developer study · Production merger and publication on hold

**Keep the kernel interface. Reject the two-call schedule as the default.** The second status call improves the worst observed delay after a device request is presented. It barely changes the fraction serviced on the reference emulator and costs 1.57 million T per maximum load. The allocation is suitable for measurement. It leaves no expansion margin in two critical RomWBW regions.

[Previous comparison](2026-12-31-banked16-load.md) · [Commands](evidence/ccp16-kernel/paired.csv) · [Device results](evidence/ccp16-kernel/ctc.json) · [Images](evidence/ccp16-kernel/images.json) · [Observations](evidence/ccp16-kernel/observations.zip) · [Reproduction](../../tools/audit16/phaseb/KERNEL.md)

## Kernel ownership

The isolated kernel patch removes all checksum calls to private CCP addresses. A Bank 0 block entry at 1199h accepts HL as running CRC, DE as source and BC as nonzero length. The shared byte update at 7AB6h takes A and HL, returns HL, and performs no I/O. The running CPX overlay uses both entries. The standalone utility remains independent. The former CCP trial range returns to its original use. The loader still checks the source stream and then independently reads the entire destination back. No caching or storage ownership change is involved.

| Bank 0 range | Ownership and accounting |
|---|---|
| 1199h–11A3h | 11-byte block loop, replacing the 28-byte bitwise loop |
| 11A4h–11B7h | 20-byte RomWBW loader wrapper, ending immediately before the shell reader. Absent on cpmsim |
| 7800h–7AB5h | RomWBW platform reader shrinks from 727 to 694 bytes. Shorter cpmsim adapters retain their layout |
| 7AB6h–7AD7h | 34-byte update in the resident kernel I/O image on both platforms |
| 7AD8h–7AFBh | Preserved for the portable fallback remapper |
| 7AFCh–7AFFh | Hardware protection mask and scratch remain untouched by the update |

Relative to the original reader and checksum code, the net change in live payload is **+4 bytes on RomWBW** and **+17 on cpmsim**, excluding padding. The reserved spans stay fixed. The overlay remains 2 KiB. There is no usable memory dividend.

The first build failed because TCAP fills the tail of the system component. Two other apparent gaps belong to prompt buffers. A trial that reached 7AFFh failed cold installation when firmware initialization wrote the protection mask. Ending at 7AFBh allowed ordinary boots but conflicted with the selector in [select.mac](../../profiles/tpa63/select.mac). That trial was discarded. Only the compacted layout is included in the comparison. The selector's raw reader hook at offset 78h is preserved.

The principal simplification is eliminating a redundant pass that initialized all 16 selectors to FFh immediately before overwriting all 16 in order. The new reader compares slot against online count directly, uses short branches within range and simplifies index calculation. The [selector tests](evidence/ccp16-kernel/selectors.txt) compare executed guest instructions with 1.5 in both TPA configurations. Each covers 8,706 initialization and control cases plus 12,288 sector-routing decisions, including every slot byte, invalid slots, writes to reserved sectors and the MD1 read-only path. The host gate and invalidation call are stubbed. Sector tests stop at the firmware boundary.

## Interrupt ownership

Only the RomWBW source and readback loops call the wrapper. It processes two 64-byte halves, preserving IX and IY around status calls through the existing firmware vector save/restore path. Checksums elsewhere have no implicit service calls. cpmsim uses the pure block entry and its existing I/O path. There is no new unconditional EI across a bank switch and no equivalent cpmsim CTC service claim.

The two roughly 3.93 million T gaps on RomWBW 63K are in the application. At 300,000 T into each interval the trace samples mapping 3534h and PCs in BIG.COM's 0135h–0142h verification loop. The guest scans 0200h through FCFFh twice. Each pass covers 64,256 bytes at about 61 T per iteration, accounting for about 3.92 million T. Bank 0 is mapped as 3332h. Changing the loader's checksum cannot remove those two gaps. Application entry interrupt policy and vector ownership deserve a separate review before changing either. A further roughly 0.93 million T gap includes substantial Bank 0 page 44h activity. One sample does not establish that routine as the sole cause.

The CTC fixture measures only the loader, with an actual emulated device, a private IM2 vector, acknowledgement, return and SP checks. A successful return before the next expiry counts as timely. The final event without a subsequent expiry is unscored. A diagnostic single-call fixture bypasses the half-record split after boot, retaining the original BC of 128. A preliminary attempt to alter sealed media directly was refused by core verification and excluded. The quick observer adds an emulator poll. It is a sensitivity experiment only.

| RomWBW fixture | Divisor | Expiries | Completed | Timely | Max presentation to entry, T |
|---|---:|---:|---:|---:|---:|
| 63K once | 144 | 852 | 430 | 23 | 31,987 |
| 63K twice | 144 | 870 | 439 | 25 | 25,043 |
| 63K once | 29 | 4,229 | 431 | 1 | 33,191 |
| 63K twice | 29 | 4,319 | 439 | 0 | 25,000 |
| 62K twice | 144 | 871 | 440 | 22 | 24,750 |
| 62K twice | 29 | 4,327 | 440 | 1 | 25,043 |
| 63K twice, extra host poll | 144 | 870 | 870 | 869 | 24,770 |
| 63K twice, extra host poll | 29 | 4,327 | 3,905 | 3,478 | 25,136 |

At divisor 144 the 63K loader window increased from 71,121,754 to 72,689,263 T, equivalent to 392 ms more at 4 MHz. Both schedules completed about 50.5% of expiries. The twice-per-record trial spent up to 165,629 T waiting for presentation. Following presentation its maximum observed entry delay fell by 6,944 T. These maxima cover completed requests only. Changing host scheduling substantially changes the delivery fraction. The reference result stands. Neither schedule demonstrates sustained service. The single-call experiment includes five NOPs per record and only tests the 63K loader. Replacing them in a final implementation would require new measurements.

## End-to-end comparison

Maximum COM dispatch in T-states includes execution and return. The new column uses two calls on RomWBW. The middle column is the private CCP experiment in PR #142.

| Profile | Released 1.5 | Private CCP trial | Kernel trial | Reduction from 1.5 |
|---|---:|---:|---:|---:|
| cpmsim 63K MMS | 91,619,829 | 41,360,229 | 46,264,817 | 49.5% |
| cpmsim 62K | 84,103,112 | 34,640,048 | 39,464,302 | 53.1% |
| RomWBW 63K MMS | 125,528,626 | 76,795,696 | 83,309,542 | 33.6% |
| RomWBW 62K | 116,910,787 | 68,950,355 | 75,358,091 | 35.5% |

The kernel version is slower than the previous prototype. It pays for a call and return on each byte, a general 16-bit loop counter and extra service on RomWBW. The paired result cannot isolate those costs individually. The general reader now also affects cold and shell checks, which need explicit coverage. The logical checksum is unchanged.

## Coverage and disposition

- 152 trial commands matched the first replies of 152 archived release observations on eight profiles. Plain 63K, MMS 63K, TCAP with MMS and fallback 62K ran on both platforms. Twenty test images retained checked TPA boundaries, memory, RSX and session ledgers, intact CCP and overlay checksums, and unchanged fixed MMS bytes where present. The three-bank layout, seven slots, 512-byte ceiling and original storage ownership were retained. There was no repeated seven-admission stress test.
- The [arithmetic harness](evidence/ccp16-kernel/equiv.txt) exercised assembled bytes on both platforms. Separate source and destination faults produced READ ERROR, followed by successful full-size retry, oversized refusal, RCP and echo on all four base profiles. See [cpmsim](evidence/ccp16-kernel/negative-cp.txt) and [RomWBW](evidence/ccp16-kernel/negative-rc.txt).
- Prefer one explicit service opportunity per record for the next comparison. Investigate the page 44h path and separate time waiting for presentation from time after presentation. Measure multiple phases with a real device model before promising a service rate. No new interrupt policy on behalf of transient programs.
- The build patch covers the developer driver images only. A separate slice packer reconstructs the I/O area. It would need to include the fold routine and validate its binding before deployment. A mixed old reader and new kernel is unsafe. Keep the 7AD8h fallback reservation, test an actual forced selector boot, validate recovery and upgrades, and check stack headroom, nested shells, drivers and all admissions before production integration. A direct 62K image boot does not exercise the portable selector. No independent assessment or physical hardware claim.
