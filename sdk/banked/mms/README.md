# BetterCP/M Banked MMS 1.0 developer kit

Use the matching 63K image. On cpmsim, boot with 16 banks. On the RCZ80_std 3.6.0 emulator, leave MD0 alone unless using a disposable disk and explicitly following the opt-in procedure. A successful probe means the interface is active for this invocation. Keep an ordinary CP/M path for unavailable systems.

## First call

Read example.c for the smallest C example. The sample reserves A000h for its request. Every request and owner report must lie wholly within 9000h–FCFFh. Payload buffers can occupy 0100h–FCFFh. Reserve the memory yourself and avoid live code, stack, input and output overlaps. Give READ and WRITE 192 bytes each, even to move one byte. Data can be noncontiguous in the pool. The OS handles the bank changes.

Always test the status before consuming results. Zero indicates success. Discovery returns FFh on absence or incompatible major version. The interface version is independent of the OS release. Check the major and minimum minor for features you use. Recheck availability after restart. A handle is an opaque four-byte value, valid only for its current owner and lifetime. TRANSFER needs a grant from the OS. An owner number from STAT is insufficient.

## Assembly

The packaged SDK includes `free.mac`. Build it with `z80asm -fb -ommsfree.com free.mac`. This diagnostic prints the exact free byte count in hexadecimal. Install it on a test disk if needed. Factory A0 provides `STAT MEM` and `STAT MEM DETAIL`.

Use Udo Munk's z80asm. Include mms.inc before your code and calls.inc in an executable part of the COM. Call MMS_DISCOVER and test A. DE returns the version on success. For the fourteen request operations, put the exact length and selector in the first two bytes, load DE with the block address, then call MMS_CALL. Test A explicitly. See the Q10 table for semantics. Labels in mms.inc are deliberately short for the assembler's eight significant characters. The generator maps descriptive C names to those labels.

Build the complete example with `z80asm -fb -omap.com map.mac`. The padding places the example at 9000h. MAP returns a borrowed pointer in DE. While mapped, keep code, stack, return paths, helper routines and other live data high. Never call BDOS through page zero then. Use MMS_RELEASE directly. Release failure leaves no safe low return. These demos stop high for a reset in that case. Production applications should use their controlled recovery path.

## HI-TECH C 3.09 for CP/M

Copy the headers, .c and .as sources as CP/M text (CRLF with trailing Ctrl-Z). Put the compiler passes, libraries and headers on A0. The following commands use the native compiler directly and avoid a dependency on the compiler driver's command chaining.

```
ZAS -OHTMMS.OBJ HTMMS.AS
CPP -DCPM -IA: -DZ80 -DHI_TECH_C EXAMPLE.C EXAMPLE.I
P1 EXAMPLE.I EXAMPLE.P
CGEN EXAMPLE.P EXAMPLE.AS
ZAS -OEXAMPLE.OBJ EXAMPLE.AS
LINQ -Z -C100H -OEXAMPLE.COM CRTCPM.OBJ EXAMPLE.OBJ HTMMS.OBJ LIBC.LIB
EXAMPLE
```

For the full test substitute SDKCHECK for EXAMPLE, assemble VISIT.AS into VISIT.OBJ and include VISIT.OBJ before HTMMS.OBJ in LINQ. The test assumes an idle pool with room for a 65,545-byte object, no transfer grant and the baseline metadata costs. It exercises all selectors, including refusal of an unauthorized TRANSFER. The visitor increments one mapped byte. It copies its position-independent code to B000h and requires the standard high CRT stack. The example reserves A000h for the request, A100h–A6FFh for the owner report and B000h–B03Fh for the visitor. Keep these regions free when adapting it.

The C interface uses the HI-TECH stack convention. A bare mms_call with MAP and mms_release require a fully high binding and caller. Use the visitor pattern when the C program lives low. The assembly shim returns unsigned status in HL. mms.h also offers explicit 16- and 32-bit byte packing. Define MMS_PACK_ONLY for host-side layout work. Other compilers require a matching calling convention and separate qualification.

## Maintenance

The selector and field definitions live in generate.py. Run `python3 generate.py` after changing that source, calls.inc or htmms.in. Run `python3 generate.py --check` to compare the generated include, C definitions and ZAS shim. Compilation requires no resident runtime. The compiler is external and is not redistributed. The included Q10 interface document specifies exact request sizes, status codes, register conventions and ownership rules.
