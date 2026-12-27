# Programming the 63 KiB Banked MMS profile

MMS is selectable at build time. A running system can have the gateway installed without an available pool. An application should test availability on each invocation and retain a conventional CP/M path if possible.

## Discovery and first call

The [MMSFREE source](../../src/banked/mms/free.mac) is an SDK example for both targets. Assemble `free.mac` with `z80asm -fb -ommsfree.com free.mac` in the unpacked SDK. The diagnostic prints the hexadecimal byte count for automated checks. Factory A0 uses `STAT MEM` instead. It uses a private stack and a 34-byte writable request. Its A000h buffer is a choice made by the example. Reserve the entire request and any owner report within 9000h–FCFFh, disjoint from live code, data and stack. READ and WRITE payloads may lie anywhere in 0100h–FCFFh. The [MMS SDK](../../sdk/banked/mms/README.md) supplies assembly and HI-TECH C examples and bindings.

1. Before installing any page-zero wrapper, call BDOS 12 and require HL=0022h. Check for C3h 00h FDh at 0005h and ASCII BCPB at FFF8h. Stop discovery on any mismatch.
2. Call 0005h with C=180 decimal, DE=4D53h and HL=0. Require HL=4D4Dh and D=1. E carries the minor version. A signature alone does not establish availability.
3. Put 34 and 10 decimal into bytes 0 and 1 of the block. Pass its address in DE, set C=190 decimal and call 0005h. Check A for zero before using the result. Read the four-byte little-endian free count at offset 14. MAXALLOC accounts for the metadata cost of making a new allocation.

## Access and lifetime

Use READ and WRITE for ordinary transfers. Keep object handles opaque. Free allocations when finished. Warm teardown releases the foreground owner's remaining allocations and grants. Saved bytes in reclaimed memory have no guaranteed lifetime.

Before MAP, ensure code, stack and the release continuation remain accessible with the low page absent. Save the direct FD00h gateway address. While mapped, use only that gateway for UNMAP with C=190, B=14 and DE=0. A failed release requires staying in the high view until recovery. Do not call ordinary BDOS functions while mapped.

The [approved interface target](../../specifications/MMS-Q10-INTERFACE.md) gives sizes, selectors, ownership rules, error codes and forwarding conventions. The [integration results](../../src/banked/mms/README.md) identify the tested profiles and limits. The test programs that construct additional owners or inject faults use internal test instrumentation. They are unsuitable as public application examples.
