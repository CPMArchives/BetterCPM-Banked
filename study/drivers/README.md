# RSX 2.0 device driver feasibility

A loadable synchronous character output driver worked on both emulators.
The unmodified RSX manager can manage the driver. A BIOS integration point
is necessary for transparent access from existing CP/M programs.

Base [e18bb190](https://github.com/CPMArchives/BetterCPM-Banked/commit/e18bb1902c243f3b94483d509bf83ce69d16191f).
These are disposable BASIC builds. Production sources and ROM are unchanged.

| Guest and log | Maximum COM before, during and after | Fixed MMS code | MMS free throughout sampled points |
|---|---:|---:|---:|
| [cpmsim](cpmsim-mms.txt) | 64,512 | 512/512 | 122,240 |
| [RomWBW RC2014](romwbw-mms.txt) | 64,512 | 506/512 | 244,992 |
| [cpmsim fallback](cpmsim-62.txt) | 63,488 | absent | n/a |
| [RomWBW fallback](romwbw-62.txt) | 63,488 | absent | n/a |

## What ran

The build adds a 45-byte lookup at 07C4h and a 42-byte dispatch routine
at 0510h in private bank 0. It redirects the existing LIST jump operand.
These consume existing padding, leaving 15 and 6 bytes respectively after
the routines. The second link regenerates the checksums, map and matching
utilities. It compares common, bridge, leaf engine and fixed MMS component
records to the baseline. The 87 bytes stay resident after removal.
The driver is a normal compact carrier with 128 bytes of state in a
256-byte bank 2 allocation. Its code is 18 bytes on cpmsim and 29 on RC2014.

WRITE.COM passes A through BDOS function 5, then a through the public BIOS
LIST vector derived from page zero. A test driver adds an incrementing
counter to each transmitted byte. COUNT.COM independently queries that
counter through Function 182 and the granted entry. The two writes return
to the caller before the query runs in a separate transient.

1. Without the driver the original CRT route prints Aa. The service is absent.
2. Load OTHR first, then LPTX. Reject a duplicate load. Both writes reach
   LPTX, producing Bc and a count of 02. BIG fills the advertised TPA.
3. Remove OTHR. Reload the identical driver with state preserved. De and
   04 demonstrate correct routing after relocation.
4. Four further replacements use up the seven admissions. The eighth is
   rejected. Fg and 06 show that rejection preserves the live driver.
5. Unload LPTX. Lookup fails and Aa returns. Even with no optional service
   left, another load fails until cold restart. Aa and BIG still work.

## Interpretation

The test resolves LPTX major 1 in the private projection for every byte.
It reconstructs the ordinal from a relative gate offset and calls ROUTEX
with operation 4. This internal path avoids nested BDOS calls. It assumes
trusted entries, a stable directory and one foreground operation. The gate
stride is four bytes on 63K cpmsim and seven on the other profiles. An
early fixed-stride calculation failed. Production code should use a manager
binding at registry publication so the BIOS need not decode gate addresses.

The leaf writes to the emulator console transmitter on port 1 or polls
the RC2014 ACIA at 80h and transmits at 81h. This makes output observable.
It does not establish exclusive access to a second peripheral. The test
takes over LIST regardless of IOBYTE, reserves zero for queries and gives
up after 256 unsuccessful polls without reporting a timeout. No LSTST,
binary transparency, firmware arbitration, throughput or latency guarantee
is implied. An unrelated service with a matching ID must not automatically
acquire a device in a production design.

For an initial public design, evaluate explicit device selection, atomic
binding updates and a busy check before removal. Retaining retired slots
protects old service addresses. Recycling slots would need a separate
stale-reference design. The current leaf contract prohibits changing
interrupt state or mapping and calling BIOS, BDOS or another provider.
It has a 64-byte stack budget and at most 436 payload bytes before imports.
Interrupt entry, buffering, cancellation, DMA, block transfers, open media,
boot dependencies and task switching require separate studies. No new
driver ABI, new allocator or second loader is established by this trial.

## Reproduction

Use a fresh checkout, Python 3, z80asm and cpmtools, with the existing
Banked input kit at study/drivers/inputs (disks/layout.json, disks/800
and source/demo/abi2/8000). Set DRIVER_LAB to the parent of
Banked-linear/cpmsim and RC2014/{rc2014-usb,RCZ80_std.rom}. The stock
3.6.0 ROM digest is checked. Use only disposable emulators. Each run needs
a new output directory. Starting in study/drivers, run the following.

```sh
set -eu
for platform in cpmsim romwbw
do
    python3 -B build.py "$platform" 63
    python3 -B build.py "$platform" 62
    python3 -Bu run.py "$platform" mms final
    python3 -Bu run.py "$platform" 62 final
done
```

The RC2014 test initializes the empty emulated MD0 by assigning and
detaching it before MMSINIT. Skipping initialization produced a storage
verification refusal. The test leaves all claim checks enabled. Each 62K
build boots separately. The dual-layout selector and physical hardware
were outside this test. The logs retain command responses including the
last 280 characters of longer responses. Raw terminal captures stay in runs.
